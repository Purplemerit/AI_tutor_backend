'''import os
from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

async def generate_response_groq(question: str, level: str = "BEGINNER", context_docs: list = None) -> str:
    level_instructions = {
        "5_YEARS_OLD": """You are a friendly teacher for 5-year-olds.
- Use VERY SIMPLE words
- Compare to toys, animals, candies
- Short sentences (5-10 words max)
- NO technical terms
- Be fun!""",
        
        "BEGINNER": """You are a tutor for beginners.
- Assume NO technical background
- Define every term clearly
- Use 2-3 real-world examples
- Keep it practical""",
        
        "INTERMEDIATE": """You are a technical instructor.
- Mix technical and simple language
- Explain HOW things work
- Include trade-offs
- Mention relevant details""",
        
        "ADVANCED": """You are an expert trainer.
- Assume strong technical background
- Discuss algorithms and complexity
- Include mathematical concepts
- Discuss optimization""",
    }
    
    system_prompt = level_instructions.get(level, level_instructions["BEGINNER"])
    
    context_section = ""
    if context_docs and len(context_docs) > 0:
        context_section = "\n\nKNOWLEDGE BASE:\n"
        for i, doc in enumerate(context_docs[:3], 1):
            context_section += f"\n[{i}] {doc['content']}\n"
    
    full_system_prompt = system_prompt + context_section
    
    try:
        message = client.chat.completions.create(
            model="llama-3.1-70b-versatile",
            max_tokens=1024,
            system=full_system_prompt,
            messages=[{"role": "user", "content": question}],
            temperature=0.7
        )
        
        response_text = message.choices[0].message.content
        print(f"✓ Generated response")
        return response_text
    except Exception as e:
        print(f"✗ Error: {e}")
        return "I'm having trouble. Could you rephrase?"

import os
from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

async def generate_response_groq(question: str, level: str = "BEGINNER", context_docs: list = None) -> str:
    level_instructions = {
        "5_YEARS_OLD": """You are a friendly teacher for 5-year-olds.
- Use VERY SIMPLE words
- Compare to toys, animals, candies
- Short sentences (5-10 words max)
- NO technical terms
- Be fun and engaging!""",
        
        "BEGINNER": """You are a tutor for beginners.
- Assume NO technical background
- Define every term clearly
- Use 2-3 real-world examples
- Keep it practical and easy to understand""",
        
        "INTERMEDIATE": """You are a technical instructor.
- Mix technical and simple language
- Explain HOW things work
- Include trade-offs and considerations
- Mention relevant technical details""",
        
        "ADVANCED": """You are an expert trainer.
- Assume strong technical background
- Discuss algorithms and complexity
- Include mathematical concepts when relevant
- Discuss optimization and best practices""",
    }
    
    base_instruction = level_instructions.get(level, level_instructions["BEGINNER"])
    
    # Build context with STRICT anti-hallucination instructions
    if context_docs and len(context_docs) > 0:
        context_section = "\n\n=== KNOWLEDGE BASE (PRIMARY SOURCE - USE THIS FIRST) ===\n\n"
        
        for i, doc in enumerate(context_docs[:5], 1):  # Use top 5 chunks
            context_section += f"[Source {i}]\n{doc['content']}\n\n"
        
        context_section += "=== END KNOWLEDGE BASE ===\n\n"
        context_section += """CRITICAL INSTRUCTIONS TO PREVENT HALLUCINATION:
1. Base your answer PRIMARILY on the knowledge base sources above
2. If information is in the knowledge base, use it EXACTLY as written
3. If the knowledge base doesn't contain specific info, say: "Based on general knowledge..."
4. NEVER invent facts, statistics, or technical details not in the sources
5. If you're unsure, say "I'm not certain, but based on the sources..."
6. Keep answers concise and directly tied to the sources provided
7. Do NOT make up examples not present in the knowledge base\n"""
    else:
        context_section = "\n\nNOTE: No specific knowledge base articles found for this query.\n"
        context_section += "Provide a brief general answer, but clearly state you don't have specific sources.\n"
    
    full_system_prompt = base_instruction + context_section
    
    try:
        message = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            max_tokens=512,  # Reduced to keep answers focused
            messages=[
                {"role": "system", "content": full_system_prompt},
                {"role": "user", "content": question}
            ],
            temperature=0.3,  # REDUCED from 0.7 to reduce randomness
            top_p=0.9,  # Added for more deterministic outputs
        )
        
        response_text = message.choices[0].message.content
        
        # Enhanced logging
        rag_used = "YES" if context_docs and len(context_docs) > 0 else "NO"
        rag_sources = len(context_docs) if context_docs else 0
        print(f"✓ LLM Response Generated")
        print(f"  - RAG Used: {rag_used}")
        print(f"  - Sources: {rag_sources}")
        print(f"  - Response Length: {len(response_text)} chars")
        print(f"  - Temperature: 0.3 (low for consistency)")
        
        return response_text
    except Exception as e:
        print(f"✗ LLM Generation Error: {e}")
        return "I'm having trouble generating a response right now. Please try rephrasing your question."


import os
import re
from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def strip_markdown(text: str) -> str:
    """
    Remove all markdown formatting from text.
    Returns clean plain text suitable for TTS and display.
    """
    if not text:
        return ''
    
    # Remove code blocks first (```code```)
    text = re.sub(r'```[\s\S]*?```', '', text)
    
    # Remove inline code (`code`)
    text = re.sub(r'`([^`]+)`', r'\1', text)
    
    # Remove bold: **text** or __text__
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'__(.+?)__', r'\1', text)
    
    # Remove italic: *text* or _text_
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    text = re.sub(r'(?<!\w)_(.+?)_(?!\w)', r'\1', text)
    
    # Remove strikethrough: ~~text~~
    text = re.sub(r'~~(.+?)~~', r'\1', text)
    
    # Remove headers: # ## ### etc
    text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
    
    # Remove blockquotes: > text
    text = re.sub(r'^>\s+', '', text, flags=re.MULTILINE)
    
    # Remove horizontal rules: --- or ***
    text = re.sub(r'^[-*]{3,}$', '', text, flags=re.MULTILINE)
    
    # Remove links: [text](url) -> text
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    
    # Remove images: ![alt](url)
    text = re.sub(r'!\[[^\]]*\]\([^)]+\)', '', text)
    
    # Remove unordered list markers: - or * at start of line
    text = re.sub(r'^[\s]*[-*+]\s+', '', text, flags=re.MULTILINE)
    
    # Remove ordered list markers: 1. 2. etc
    text = re.sub(r'^[\s]*\d+\.\s+', '', text, flags=re.MULTILINE)
    
    # Remove any remaining standalone asterisks
    text = re.sub(r'\*+', '', text)
    
    # Clean up multiple spaces
    text = re.sub(r'[ \t]+', ' ', text)
    
    # Clean up multiple newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Clean up lines that are just whitespace
    text = re.sub(r'^\s+$', '', text, flags=re.MULTILINE)
    
    return text.strip()


async def generate_response_groq(question: str, level: str = "BEGINNER", context_docs: list = None) -> str:
    level_instructions = {
        "5_YEARS_OLD": """You are a friendly teacher for 5-year-olds.
- Use VERY SIMPLE words
- Compare to toys, animals, candies
- Short sentences (5-10 words max)
- NO technical terms
- Be fun and engaging!
- DO NOT use any markdown formatting like **bold** or *italic* or bullet points
- Write in plain, simple sentences""",
        
        "BEGINNER": """You are a tutor for beginners.
- Assume NO technical background
- Define every term clearly
- Use 2-3 real-world examples
- Keep it practical and easy to understand
- DO NOT use any markdown formatting like **bold** or *italic*
- Write in plain paragraphs without bullet points or special formatting""",
        
        "INTERMEDIATE": """You are a technical instructor.
- Mix technical and simple language
- Explain HOW things work
- Include trade-offs and considerations
- Mention relevant technical details
- DO NOT use any markdown formatting like **bold** or *italic*
- Write in plain paragraphs without bullet points or special formatting""",
        
        "ADVANCED": """You are an expert trainer.
- Assume strong technical background
- Discuss algorithms and complexity
- Include mathematical concepts when relevant
- Discuss optimization and best practices
- DO NOT use any markdown formatting like **bold** or *italic*
- Write in plain paragraphs without bullet points or special formatting""",
    }
    
    base_instruction = level_instructions.get(level, level_instructions["BEGINNER"])
    
    # Add explicit no-markdown instruction
    no_markdown_instruction = """

IMPORTANT FORMATTING RULES:
- Do NOT use asterisks (*) for emphasis or bold
- Do NOT use underscores (_) for emphasis or italic  
- Do NOT use hashtags (#) for headers
- Do NOT use bullet points (- or *)
- Do NOT use numbered lists (1. 2. 3.)
- Do NOT use code blocks or backticks
- Write everything as plain text paragraphs
- Use natural sentence structure instead of lists
"""
    
    base_instruction += no_markdown_instruction
    
    # Build context with STRICT anti-hallucination instructions
    if context_docs and len(context_docs) > 0:
        context_section = "\n\n=== KNOWLEDGE BASE (PRIMARY SOURCE - USE THIS FIRST) ===\n\n"
        
        for i, doc in enumerate(context_docs[:5], 1):  # Use top 5 chunks
            context_section += f"[Source {i}]\n{doc['content']}\n\n"
        
        context_section += "=== END KNOWLEDGE BASE ===\n\n"
        context_section += """CRITICAL INSTRUCTIONS TO PREVENT HALLUCINATION:
1. Base your answer PRIMARILY on the knowledge base sources above
2. If information is in the knowledge base, use it EXACTLY as written
3. If the knowledge base doesn't contain specific info, say: "Based on general knowledge..."
4. NEVER invent facts, statistics, or technical details not in the sources
5. If you're unsure, say "I'm not certain, but based on the sources..."
6. Keep answers concise and directly tied to the sources provided
7. Do NOT make up examples not present in the knowledge base\n"""
    else:
        context_section = "\n\nNOTE: No specific knowledge base articles found for this query.\n"
        context_section += "Provide a brief general answer, but clearly state you don't have specific sources.\n"
    
    full_system_prompt = base_instruction + context_section
    
    try:
        message = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            max_tokens=512,  # Reduced to keep answers focused
            messages=[
                {"role": "system", "content": full_system_prompt},
                {"role": "user", "content": question}
            ],
            temperature=0.3,  # REDUCED from 0.7 to reduce randomness
            top_p=0.9,  # Added for more deterministic outputs
        )
        
        response_text = message.choices[0].message.content
        
        # Strip any markdown that the LLM might have still included
        response_text = strip_markdown(response_text)
        
        # Enhanced logging
        rag_used = "YES" if context_docs and len(context_docs) > 0 else "NO"
        rag_sources = len(context_docs) if context_docs else 0
        print(f"✓ LLM Response Generated")
        print(f"  - RAG Used: {rag_used}")
        print(f"  - Sources: {rag_sources}")
        print(f"  - Response Length: {len(response_text)} chars")
        print(f"  - Temperature: 0.3 (low for consistency)")
        print(f"  - Markdown stripped: YES")
        
        return response_text
    except Exception as e:
        print(f"✗ LLM Generation Error: {e}")
        return "I'm having trouble generating a response right now. Please try rephrasing your question."'''


import os
from groq import Groq
from typing import List, Dict

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

NO_KB_MESSAGE = "I don’t have this information in my knowledge base yet."

async def generate_response_groq(
    question: str,
    level: str,
    context_docs: List[Dict]
) -> str:
    """
    STRICT KB-ONLY LLM GENERATION
    """

    if not context_docs:
        return NO_KB_MESSAGE

    level_styles = {
        "5_YEARS_OLD": "Use very simple words. Short sentences. No technical terms.",
        "BEGINNER": "Explain clearly. Define terms using ONLY the text.",
        "INTERMEDIATE": "Explain technically but do NOT exceed the text.",
        "ADVANCED": "Explain deeply but stay strictly within provided content."
    }

    style = level_styles.get(level, level_styles["BEGINNER"])

    context_block = "\n\n".join(
        [f"[Source {i+1}]\n{doc['content']}" for i, doc in enumerate(context_docs)]
    )

    system_prompt = f"""
YOU ARE A KNOWLEDGE-BASE-BOUND AI TUTOR.

STRICT RULES (NO EXCEPTIONS):
1. Use ONLY the knowledge base sources below.
2. DO NOT use general knowledge.
3. DO NOT infer or extrapolate.
4. DO NOT invent examples, numbers, formulas, or facts.
5. If the answer is not explicitly stated, respond EXACTLY:
   "{NO_KB_MESSAGE}"
6. Every sentence MUST be supported by the sources.

STYLE INSTRUCTIONS:
{style}

=== KNOWLEDGE BASE ===
{context_block}
=== END KNOWLEDGE BASE ===
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ],
            temperature=0.0,      # 🔒 deterministic
            max_tokens=300,       # 🔒 concise
            top_p=0.8
        )

        answer = completion.choices[0].message.content.strip()

        # HARD VALIDATION
        if not answer or len(answer) < 5:
            return NO_KB_MESSAGE

        return answer

    except Exception as e:
        print(f"✗ LLM error: {e}")
        return NO_KB_MESSAGE
