from chromadb import Client
import re

class RAGPipeline:
    def __init__(self):
        self.client = Client()
        self.collection = self.client.get_or_create_collection(
            name="ai_tutor_kb",
            metadata={"hnsw:space": "cosine"}
        )
        
        if self.collection.count() == 0:
            self.load_knowledge_base()
        
        print(f"✓ RAG initialized with {self.collection.count()} documents")
    
    def chunk_text(self, text: str, chunk_size: int = 150, overlap: int = 30) -> list:
        """Split text into overlapping chunks by sentences"""
        # Split by sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence.split())
            
            if current_length + sentence_length > chunk_size and current_chunk:
                # Save current chunk
                chunks.append(' '.join(current_chunk))
                
                # Start new chunk with overlap
                overlap_sentences = current_chunk[-2:] if len(current_chunk) >= 2 else current_chunk
                current_chunk = overlap_sentences + [sentence]
                current_length = sum(len(s.split()) for s in current_chunk)
            else:
                current_chunk.append(sentence)
                current_length += sentence_length
        
        # Add remaining chunk
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks if chunks else [text]
    
    def load_knowledge_base(self):
        """Load AI knowledge base documents with proper chunking"""
        
        base_documents = [
            # ========== 5-YEAR-OLD LEVEL ==========
            {
                "id": "ai_5yo_001",
                "content": "Artificial Intelligence is like a super smart robot. It learns by seeing lots and lots of examples. If you show it 100 pictures of cats, it learns what cats look like. Then when you show it a new picture, it can say 'That's a cat!' AI doesn't get tired, doesn't need sleep, and can work very fast. You use AI every day - your phone recognizes your face, Netflix knows movies you like, and games have smart characters that play against you.",
                "level": "5_YEARS_OLD",
                "topic": "what_is_ai"
            },
            {
                "id": "ai_5yo_002",
                "content": "Machine Learning is when a computer learns from many examples instead of you telling it exact instructions. Imagine teaching your little sister to find apples. You don't give her a scientific definition. You show her 50 red apples, green apples, big apples, small apples. After seeing many apples, she learns to find apples anywhere! That's machine learning. The computer sees many examples and learns the pattern.",
                "level": "5_YEARS_OLD",
                "topic": "machine_learning"
            },
            {
                "id": "ai_5yo_003",
                "content": "A Neural Network is like a robot brain made of tiny pieces connected together. Your real brain has billions of connections. When you learn something, these connections get stronger. A neural network works the same way! It has artificial neurons connected together. When it learns, the connections get stronger. This helps it get better at recognizing patterns, just like your brain gets better at remembering things.",
                "level": "5_YEARS_OLD",
                "topic": "neural_networks"
            },
            
            # ========== BEGINNER LEVEL ==========
            {
                "id": "ai_beginner_001",
                "content": "Artificial Intelligence refers to computer systems designed to perform intelligent tasks that traditionally required human cognition. AI systems can perceive environments through sensors, process information, learn from data, make decisions, and take actions. Modern AI applications include virtual assistants, recommendation systems, autonomous vehicles, medical diagnostic tools, and game-playing AI. The key distinction from traditional software is that AI systems improve their performance through learning from data and experience, rather than following only pre-programmed instructions.",
                "level": "BEGINNER", 
                "topic": "what_is_ai"
            },
            {
                "id": "ai_beginner_002",
                "content": "AI works by processing input data through mathematical functions (algorithms) to produce meaningful outputs. The process involves several stages: First, raw data is collected and prepared. Second, the system identifies relevant features. Third, algorithms process these features to find patterns. Fourth, the system produces predictions or decisions. Fifth, these outputs are evaluated for accuracy. The system improves by adjusting internal parameters when errors occur. This cycle repeats until the system achieves desired performance levels.",
                "level": "BEGINNER",
                "topic": "what_is_ai"
            },
            {
                "id": "ml_beginner_001",
                "content": "Machine Learning is the subset of AI that focuses on algorithms that learn from data. Rather than explicitly programming every rule, machine learning systems identify patterns in data automatically. The typical workflow includes data collection, data preprocessing, feature selection, model training, validation, and deployment. Key components are the algorithm (mathematical approach), the data (examples to learn from), and the objective function (measure of success). Common applications include spam filtering, recommendation systems, fraud detection, and predictive analytics.",
                "level": "BEGINNER",
                "topic": "machine_learning"
            },
            {
                "id": "ml_beginner_002",
                "content": "Three main types of machine learning exist. Supervised Learning uses labeled data (input-output pairs) to train models. Examples include predicting house prices from features or classifying emails as spam or not spam. Unsupervised Learning finds patterns in unlabeled data, such as grouping customers by purchasing behavior. Reinforcement Learning trains agents through rewards and penalties, like teaching a computer to play chess by giving points for winning. Most real-world applications combine multiple approaches for best results.",
                "level": "BEGINNER",
                "topic": "machine_learning"
            },
            {
                "id": "nn_beginner_001",
                "content": "A Neural Network is a computational model inspired by biological brains, consisting of interconnected nodes (artificial neurons) organized in layers. Each neuron receives weighted inputs, sums them, applies an activation function, and produces output. The network learns by adjusting weights through backpropagation - a process where errors are calculated and propagated backward through the network to update weights. Key parameters include learning rate (how fast weights change), batch size (how many examples before updating), and number of layers and neurons (network architecture or capacity).",
                "level": "BEGINNER",
                "topic": "neural_networks"
            },
            {
                "id": "nn_beginner_002",
                "content": "Activation functions enable neural networks to learn non-linear relationships. Common activation functions include: ReLU (Rectified Linear Unit) - outputs max(0, x) and is computationally efficient; Sigmoid - outputs values between 0 and 1, good for binary classification; Tanh - outputs between -1 and 1; Softmax - used for multi-class classification. The choice of activation function affects what patterns the network can learn. Deep networks with many layers require careful selection of activation functions to train effectively without vanishing or exploding gradients.",
                "level": "BEGINNER",
                "topic": "neural_networks"
            },
            {
                "id": "dl_beginner_001",
                "content": "Deep Learning uses artificial neural networks with many layers (typically 10 or more) to learn hierarchical representations of data. Each layer learns features at different levels of abstraction - early layers detect simple patterns like edges, middle layers detect shapes, and deep layers detect complex concepts. Convolutional Neural Networks (CNNs) are specialized for images, using convolutional filters to detect spatial patterns. Recurrent Neural Networks (RNNs) are specialized for sequential data, maintaining memory of previous inputs. Deep learning achieves state-of-the-art performance on many tasks including image recognition and natural language processing.",
                "level": "BEGINNER",
                "topic": "deep_learning"
            },
            
            # ========== INTERMEDIATE LEVEL ==========
            {
                "id": "ai_intermediate_001",
                "content": "Contemporary AI systems integrate multiple components: perception modules for understanding sensory data, reasoning engines for decision-making, planning systems for determining action sequences, and learning mechanisms for improving from experience. Modern deep learning approaches have enabled AI systems to achieve human-level performance on specific tasks. Key challenges include scalability (handling large data volumes), interpretability (understanding why decisions are made), robustness (performing reliably in varied conditions), and safety (avoiding harmful outcomes). Current research focuses on more general AI systems that can transfer learning across domains.",
                "level": "INTERMEDIATE",
                "topic": "what_is_ai"
            },
            {
                "id": "ml_intermediate_001",
                "content": "The machine learning workflow involves critical preprocessing steps: handling missing values through deletion, imputation, or prediction; normalizing features to similar scales; encoding categorical variables; and addressing class imbalance. Feature engineering creates new meaningful features through domain knowledge and statistical analysis. Model selection involves choosing algorithms appropriate for the problem type and data characteristics. Training uses optimization algorithms like Stochastic Gradient Descent or Adam to minimize loss functions. Validation through cross-validation and held-out test sets ensures generalization to unseen data. Hyperparameter tuning optimizes performance through systematic search or Bayesian optimization.",
                "level": "INTERMEDIATE",
                "topic": "machine_learning"
            },
            {
                "id": "ml_intermediate_002",
                "content": "Common machine learning algorithms include Linear Regression for continuous output prediction, Logistic Regression for binary classification, Decision Trees for interpretable models, Random Forests combining multiple trees for robust predictions, Support Vector Machines for binary classification with optimal margins, K-Means clustering for grouping similar data points, and Gradient Boosting for sequential model improvement. Each algorithm has specific strengths - Decision Trees are interpretable but prone to overfitting; Random Forests are robust but less interpretable; SVMs work well in high dimensions; Boosting achieves high accuracy through ensemble methods. Algorithm selection depends on data characteristics, interpretability requirements, and performance needs.",
                "level": "INTERMEDIATE",
                "topic": "machine_learning"
            },
            {
                "id": "nn_intermediate_001",
                "content": "Training neural networks involves several critical techniques. Batch normalization normalizes layer inputs to improve training stability and speed. Dropout randomly deactivates neurons during training to prevent overfitting. Regularization (L1 or L2) adds penalty terms for large weights to encourage simpler models. Early stopping halts training when validation performance stops improving. Learning rate scheduling adjusts the learning rate during training for better convergence. Gradient clipping prevents exploding gradients in deep networks. These techniques address common training problems like vanishing/exploding gradients, overfitting, and instability. Proper application significantly improves final model performance and training efficiency.",
                "level": "INTERMEDIATE",
                "topic": "neural_networks"
            },
            {
                "id": "transformer_intermediate_001",
                "content": "The Transformer architecture uses self-attention mechanisms where each element can attend to all other elements simultaneously. Multi-head attention computes attention multiple times in parallel, capturing different types of relationships. Positional encoding preserves information about element order since self-attention lacks inherent sequential processing. Layer normalization and residual connections enable training very deep networks. The architecture processes entire sequences in parallel (unlike RNNs), enabling faster training. Transformers achieve state-of-the-art results in machine translation, language modeling, and many other tasks. Models like GPT, BERT, and T5 demonstrate the versatility and power of transformer-based approaches. Key advantages include parallelizability, interpretability through attention visualization, and effectiveness on long-range dependencies.",
                "level": "INTERMEDIATE",
                "topic": "transformers"
            },
            
            # ========== ADVANCED LEVEL ==========
            {
                "id": "ai_advanced_001",
                "content": "State-of-the-art AI systems employ transformer-based architectures with billions of parameters trained on massive datasets through self-supervised learning. Scaling laws demonstrate predictable performance improvements with increased model size, data volume, and computational resources. Emergent capabilities appear at certain scale thresholds, enabling few-shot learning and in-context adaptation. Key architectural innovations include sparse models (selective neuron activation), mixture of experts (routing different inputs to specialized networks), and efficient attention mechanisms (linear complexity alternatives). Current research addresses fundamental limitations including knowledge cutoffs, hallucination (generating plausible but false information), lack of true reasoning, and computational inefficiency. These systems represent significant progress but fall short of artificial general intelligence.",
                "level": "ADVANCED",
                "topic": "what_is_ai"
            },
            {
                "id": "llm_advanced_001",
                "content": "Large Language Models employ causal attention masked self-attention to predict next tokens autoregressively. Training uses cross-entropy loss optimized through gradient descent on massive corpus. Reinforcement Learning from Human Feedback (RLHF) aligns model outputs with human preferences through reward models trained on preference data. This involves pre-training on unsupervised text, supervised fine-tuning on high-quality examples, and RL optimization using model-generated completions ranked by human raters. Emergent abilities including in-context learning, chain-of-thought reasoning, and code generation appear without explicit training. Fine-tuning on downstream tasks leverages pre-trained representations efficiently. Challenges include managing context windows, reducing hallucination, improving reasoning, and understanding decision processes.",
                "level": "ADVANCED",
                "topic": "llm"
            },
            {
                "id": "meta_learning_advanced_001",
                "content": "Meta-learning enables learning from limited examples through Model-Agnostic Meta-Learning (MAML) and related approaches. The principle involves training on diverse tasks such that the learned model quickly adapts to new tasks with few gradient steps. MAML computes meta-gradients through differentiation of the learning process itself. Prototypical networks learn metric spaces where classification occurs through distance to class prototypes. This enables few-shot learning (learning from 1-5 examples) and one-shot learning (learning from single example). Applications include rapid adaptation to new languages, recognizing new character sets, and transferring knowledge across related domains. Meta-learning connects to learning how to learn and represents an important direction for sample-efficient AI.",
                "level": "ADVANCED",
                "topic": "meta_learning"
            },
            {
                "id": "causal_ai_advanced_001",
                "content": "Causal AI extends beyond correlation to understand cause-and-effect relationships through causal graphs, structural causal models, and interventional analysis. Causal inference enables counterfactual reasoning (what would happen if we changed this variable?) and identification of confounding variables. Do-calculus provides formal rules for causal reasoning from observational data. Applications include medical treatment effect estimation, policy decision-making, and root cause analysis. Key challenges include incomplete data, unobserved confounders, and computational complexity. Causal approaches improve robustness by ensuring models capture genuine causal mechanisms rather than spurious correlations that may change in different contexts. Integration of causal reasoning with deep learning remains an active research direction.",
                "level": "ADVANCED",
                "topic": "causal_ai"
            },
            {
                "id": "rl_advanced_001",
                "content": "Advanced reinforcement learning combines deep neural networks with value-based and policy-based methods. Deep Q-Networks (DQN) use neural networks to approximate Q-values (expected cumulative reward for actions), enabling learning in high-dimensional state spaces. Policy gradient methods directly optimize policy through gradient ascent on expected return. Actor-Critic methods combine both approaches - actor learns policy, critic learns value function. Proximal Policy Optimization (PPO) improves training stability through clipped objective functions. Trust Region Policy Optimization (TRPO) constrains policy changes to trusted regions. Exploration-exploitation balance addresses fundamental tradeoff between trying new actions (exploration) and leveraging known good actions (exploitation). Entropy regularization encourages exploration. Applications include game-playing (Atari, Go, Chess), robotics control, and autonomous driving. Sample efficiency and stability remain key challenges.",
                "level": "ADVANCED",
                "topic": "reinforcement_learning"
            },
        ]
        
        # Process and chunk all documents
        chunk_id_counter = 0
        
        for doc in base_documents:
            chunks = self.chunk_text(doc["content"], chunk_size=100, overlap=20)
            
            for i, chunk in enumerate(chunks):
                chunk_id = f"{doc['id']}_chunk_{i}"
                
                self.collection.add(
                    ids=[chunk_id],
                    documents=[chunk],
                    metadatas=[{
                        "level": doc["level"],
                        "topic": doc["topic"],
                        "parent_id": doc["id"],
                        "chunk_index": i
                    }]
                )
                chunk_id_counter += 1
        
        print(f"✓ Loaded {len(base_documents)} base documents into {chunk_id_counter} chunks")
    
    def search(self, query: str, level: str = None, k: int = 5) -> list:
        try:
            where_filter = None
            if level:
                where_filter = {"level": {"$eq": level}}
            
            results = self.collection.query(
                query_texts=[query],
                n_results=k,
                where=where_filter
            )
            
            documents = []
            if results and results["documents"] and len(results["documents"]) > 0:
                for doc, metadata in zip(results["documents"][0], results["metadatas"][0]):
                    documents.append({
                        "content": doc,
                        "level": metadata.get("level", level),
                        "topic": metadata.get("topic", ""),
                        "relevance_score": "high"  # ChromaDB returns by relevance
                    })
            
            print(f"✓ RAG Search: Found {len(documents)} chunks for query: '{query[:50]}...'")
            return documents
        except Exception as e:
            print(f"✗ Search error: {e}")
            return []

'''from chromadb import Client
import re
from typing import List, Dict

SIMILARITY_THRESHOLD = 0.75  # 🔒 HARD RAG GATE

class RAGPipeline:
    def __init__(self):
        self.client = Client()
        self.collection = self.client.get_or_create_collection(
            name="ai_tutor_kb",
            metadata={"hnsw:space": "cosine"}
        )

        if self.collection.count() == 0:
            self.load_knowledge_base()

        print(f"✓ RAG initialized with {self.collection.count()} documents")

    def chunk_text(self, text: str, chunk_size: int = 150, overlap: int = 30) -> List[str]:
        sentences = re.split(r'(?<=[.!?])\s+', text)

        chunks, current_chunk, current_len = [], [], 0

        for s in sentences:
            s_len = len(s.split())
            if current_len + s_len > chunk_size and current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk = current_chunk[-2:] + [s]
                current_len = sum(len(x.split()) for x in current_chunk)
            else:
                current_chunk.append(s)
                current_len += s_len

        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks

    def load_knowledge_base(self):
        """
        LOADS INLINE KNOWLEDGE BASE
        (unchanged from your original design)
        """

        base_documents = [
            
            # ========== 5-YEAR-OLD LEVEL ==========
            {
                "id": "ai_5yo_001",
                "content": "Artificial Intelligence is like a super smart robot. It learns by seeing lots and lots of examples. If you show it 100 pictures of cats, it learns what cats look like. Then when you show it a new picture, it can say 'That's a cat!' AI doesn't get tired, doesn't need sleep, and can work very fast. You use AI every day - your phone recognizes your face, Netflix knows movies you like, and games have smart characters that play against you.",
                "level": "5_YEARS_OLD",
                "topic": "what_is_ai"
            },
            {
                "id": "ai_5yo_002",
                "content": "Machine Learning is when a computer learns from many examples instead of you telling it exact instructions. Imagine teaching your little sister to find apples. You don't give her a scientific definition. You show her 50 red apples, green apples, big apples, small apples. After seeing many apples, she learns to find apples anywhere! That's machine learning. The computer sees many examples and learns the pattern.",
                "level": "5_YEARS_OLD",
                "topic": "machine_learning"
            },
            {
                "id": "ai_5yo_003",
                "content": "A Neural Network is like a robot brain made of tiny pieces connected together. Your real brain has billions of connections. When you learn something, these connections get stronger. A neural network works the same way! It has artificial neurons connected together. When it learns, the connections get stronger. This helps it get better at recognizing patterns, just like your brain gets better at remembering things.",
                "level": "5_YEARS_OLD",
                "topic": "neural_networks"
            },
            
            # ========== BEGINNER LEVEL ==========
            {
                "id": "ai_beginner_001",
                "content": "Artificial Intelligence refers to computer systems designed to perform intelligent tasks that traditionally required human cognition. AI systems can perceive environments through sensors, process information, learn from data, make decisions, and take actions. Modern AI applications include virtual assistants, recommendation systems, autonomous vehicles, medical diagnostic tools, and game-playing AI. The key distinction from traditional software is that AI systems improve their performance through learning from data and experience, rather than following only pre-programmed instructions.",
                "level": "BEGINNER", 
                "topic": "what_is_ai"
            },
            {
                "id": "ai_beginner_002",
                "content": "AI works by processing input data through mathematical functions (algorithms) to produce meaningful outputs. The process involves several stages: First, raw data is collected and prepared. Second, the system identifies relevant features. Third, algorithms process these features to find patterns. Fourth, the system produces predictions or decisions. Fifth, these outputs are evaluated for accuracy. The system improves by adjusting internal parameters when errors occur. This cycle repeats until the system achieves desired performance levels.",
                "level": "BEGINNER",
                "topic": "what_is_ai"
            },
            {
                "id": "ml_beginner_001",
                "content": "Machine Learning is the subset of AI that focuses on algorithms that learn from data. Rather than explicitly programming every rule, machine learning systems identify patterns in data automatically. The typical workflow includes data collection, data preprocessing, feature selection, model training, validation, and deployment. Key components are the algorithm (mathematical approach), the data (examples to learn from), and the objective function (measure of success). Common applications include spam filtering, recommendation systems, fraud detection, and predictive analytics.",
                "level": "BEGINNER",
                "topic": "machine_learning"
            },
            {
                "id": "ml_beginner_002",
                "content": "Three main types of machine learning exist. Supervised Learning uses labeled data (input-output pairs) to train models. Examples include predicting house prices from features or classifying emails as spam or not spam. Unsupervised Learning finds patterns in unlabeled data, such as grouping customers by purchasing behavior. Reinforcement Learning trains agents through rewards and penalties, like teaching a computer to play chess by giving points for winning. Most real-world applications combine multiple approaches for best results.",
                "level": "BEGINNER",
                "topic": "machine_learning"
            },
            {
                "id": "nn_beginner_001",
                "content": "A Neural Network is a computational model inspired by biological brains, consisting of interconnected nodes (artificial neurons) organized in layers. Each neuron receives weighted inputs, sums them, applies an activation function, and produces output. The network learns by adjusting weights through backpropagation - a process where errors are calculated and propagated backward through the network to update weights. Key parameters include learning rate (how fast weights change), batch size (how many examples before updating), and number of layers and neurons (network architecture or capacity).",
                "level": "BEGINNER",
                "topic": "neural_networks"
            },
            {
                "id": "nn_beginner_002",
                "content": "Activation functions enable neural networks to learn non-linear relationships. Common activation functions include: ReLU (Rectified Linear Unit) - outputs max(0, x) and is computationally efficient; Sigmoid - outputs values between 0 and 1, good for binary classification; Tanh - outputs between -1 and 1; Softmax - used for multi-class classification. The choice of activation function affects what patterns the network can learn. Deep networks with many layers require careful selection of activation functions to train effectively without vanishing or exploding gradients.",
                "level": "BEGINNER",
                "topic": "neural_networks"
            },
            {
                "id": "dl_beginner_001",
                "content": "Deep Learning uses artificial neural networks with many layers (typically 10 or more) to learn hierarchical representations of data. Each layer learns features at different levels of abstraction - early layers detect simple patterns like edges, middle layers detect shapes, and deep layers detect complex concepts. Convolutional Neural Networks (CNNs) are specialized for images, using convolutional filters to detect spatial patterns. Recurrent Neural Networks (RNNs) are specialized for sequential data, maintaining memory of previous inputs. Deep learning achieves state-of-the-art performance on many tasks including image recognition and natural language processing.",
                "level": "BEGINNER",
                "topic": "deep_learning"
            },
            
            # ========== INTERMEDIATE LEVEL ==========
            {
                "id": "ai_intermediate_001",
                "content": "Contemporary AI systems integrate multiple components: perception modules for understanding sensory data, reasoning engines for decision-making, planning systems for determining action sequences, and learning mechanisms for improving from experience. Modern deep learning approaches have enabled AI systems to achieve human-level performance on specific tasks. Key challenges include scalability (handling large data volumes), interpretability (understanding why decisions are made), robustness (performing reliably in varied conditions), and safety (avoiding harmful outcomes). Current research focuses on more general AI systems that can transfer learning across domains.",
                "level": "INTERMEDIATE",
                "topic": "what_is_ai"
            },
            {
                "id": "ml_intermediate_001",
                "content": "The machine learning workflow involves critical preprocessing steps: handling missing values through deletion, imputation, or prediction; normalizing features to similar scales; encoding categorical variables; and addressing class imbalance. Feature engineering creates new meaningful features through domain knowledge and statistical analysis. Model selection involves choosing algorithms appropriate for the problem type and data characteristics. Training uses optimization algorithms like Stochastic Gradient Descent or Adam to minimize loss functions. Validation through cross-validation and held-out test sets ensures generalization to unseen data. Hyperparameter tuning optimizes performance through systematic search or Bayesian optimization.",
                "level": "INTERMEDIATE",
                "topic": "machine_learning"
            },
            {
                "id": "ml_intermediate_002",
                "content": "Common machine learning algorithms include Linear Regression for continuous output prediction, Logistic Regression for binary classification, Decision Trees for interpretable models, Random Forests combining multiple trees for robust predictions, Support Vector Machines for binary classification with optimal margins, K-Means clustering for grouping similar data points, and Gradient Boosting for sequential model improvement. Each algorithm has specific strengths - Decision Trees are interpretable but prone to overfitting; Random Forests are robust but less interpretable; SVMs work well in high dimensions; Boosting achieves high accuracy through ensemble methods. Algorithm selection depends on data characteristics, interpretability requirements, and performance needs.",
                "level": "INTERMEDIATE",
                "topic": "machine_learning"
            },
            {
                "id": "nn_intermediate_001",
                "content": "Training neural networks involves several critical techniques. Batch normalization normalizes layer inputs to improve training stability and speed. Dropout randomly deactivates neurons during training to prevent overfitting. Regularization (L1 or L2) adds penalty terms for large weights to encourage simpler models. Early stopping halts training when validation performance stops improving. Learning rate scheduling adjusts the learning rate during training for better convergence. Gradient clipping prevents exploding gradients in deep networks. These techniques address common training problems like vanishing/exploding gradients, overfitting, and instability. Proper application significantly improves final model performance and training efficiency.",
                "level": "INTERMEDIATE",
                "topic": "neural_networks"
            },
            {
                "id": "transformer_intermediate_001",
                "content": "The Transformer architecture uses self-attention mechanisms where each element can attend to all other elements simultaneously. Multi-head attention computes attention multiple times in parallel, capturing different types of relationships. Positional encoding preserves information about element order since self-attention lacks inherent sequential processing. Layer normalization and residual connections enable training very deep networks. The architecture processes entire sequences in parallel (unlike RNNs), enabling faster training. Transformers achieve state-of-the-art results in machine translation, language modeling, and many other tasks. Models like GPT, BERT, and T5 demonstrate the versatility and power of transformer-based approaches. Key advantages include parallelizability, interpretability through attention visualization, and effectiveness on long-range dependencies.",
                "level": "INTERMEDIATE",
                "topic": "transformers"
            },
            
            # ========== ADVANCED LEVEL ==========
            {
                "id": "ai_advanced_001",
                "content": "State-of-the-art AI systems employ transformer-based architectures with billions of parameters trained on massive datasets through self-supervised learning. Scaling laws demonstrate predictable performance improvements with increased model size, data volume, and computational resources. Emergent capabilities appear at certain scale thresholds, enabling few-shot learning and in-context adaptation. Key architectural innovations include sparse models (selective neuron activation), mixture of experts (routing different inputs to specialized networks), and efficient attention mechanisms (linear complexity alternatives). Current research addresses fundamental limitations including knowledge cutoffs, hallucination (generating plausible but false information), lack of true reasoning, and computational inefficiency. These systems represent significant progress but fall short of artificial general intelligence.",
                "level": "ADVANCED",
                "topic": "what_is_ai"
            },
            {
                "id": "llm_advanced_001",
                "content": "Large Language Models employ causal attention masked self-attention to predict next tokens autoregressively. Training uses cross-entropy loss optimized through gradient descent on massive corpus. Reinforcement Learning from Human Feedback (RLHF) aligns model outputs with human preferences through reward models trained on preference data. This involves pre-training on unsupervised text, supervised fine-tuning on high-quality examples, and RL optimization using model-generated completions ranked by human raters. Emergent abilities including in-context learning, chain-of-thought reasoning, and code generation appear without explicit training. Fine-tuning on downstream tasks leverages pre-trained representations efficiently. Challenges include managing context windows, reducing hallucination, improving reasoning, and understanding decision processes.",
                "level": "ADVANCED",
                "topic": "llm"
            },
            {
                "id": "meta_learning_advanced_001",
                "content": "Meta-learning enables learning from limited examples through Model-Agnostic Meta-Learning (MAML) and related approaches. The principle involves training on diverse tasks such that the learned model quickly adapts to new tasks with few gradient steps. MAML computes meta-gradients through differentiation of the learning process itself. Prototypical networks learn metric spaces where classification occurs through distance to class prototypes. This enables few-shot learning (learning from 1-5 examples) and one-shot learning (learning from single example). Applications include rapid adaptation to new languages, recognizing new character sets, and transferring knowledge across related domains. Meta-learning connects to learning how to learn and represents an important direction for sample-efficient AI.",
                "level": "ADVANCED",
                "topic": "meta_learning"
            },
            {
                "id": "causal_ai_advanced_001",
                "content": "Causal AI extends beyond correlation to understand cause-and-effect relationships through causal graphs, structural causal models, and interventional analysis. Causal inference enables counterfactual reasoning (what would happen if we changed this variable?) and identification of confounding variables. Do-calculus provides formal rules for causal reasoning from observational data. Applications include medical treatment effect estimation, policy decision-making, and root cause analysis. Key challenges include incomplete data, unobserved confounders, and computational complexity. Causal approaches improve robustness by ensuring models capture genuine causal mechanisms rather than spurious correlations that may change in different contexts. Integration of causal reasoning with deep learning remains an active research direction.",
                "level": "ADVANCED",
                "topic": "causal_ai"
            },
            {
                "id": "rl_advanced_001",
                "content": "Advanced reinforcement learning combines deep neural networks with value-based and policy-based methods. Deep Q-Networks (DQN) use neural networks to approximate Q-values (expected cumulative reward for actions), enabling learning in high-dimensional state spaces. Policy gradient methods directly optimize policy through gradient ascent on expected return. Actor-Critic methods combine both approaches - actor learns policy, critic learns value function. Proximal Policy Optimization (PPO) improves training stability through clipped objective functions. Trust Region Policy Optimization (TRPO) constrains policy changes to trusted regions. Exploration-exploitation balance addresses fundamental tradeoff between trying new actions (exploration) and leveraging known good actions (exploitation). Entropy regularization encourages exploration. Applications include game-playing (Atari, Go, Chess), robotics control, and autonomous driving. Sample efficiency and stability remain key challenges.",
                "level": "ADVANCED",
                "topic": "reinforcement_learning"
            },
        ]

        for doc in base_documents:
            chunks = self.chunk_text(doc["content"])
            for i, chunk in enumerate(chunks):
                self.collection.add(
                    ids=[f"{doc['id']}_chunk_{i}"],
                    documents=[chunk],
                    metadatas=[{
                        "level": doc["level"],
                        "topic": doc["topic"]
                    }]
                )

        print(f"✓ Loaded {len(base_documents)} documents into RAG")

    def search(self, query: str, level: str, k: int = 5) -> List[Dict]:
        """
        STRICT RAG SEARCH WITH SIMILARITY FILTER
        """

        results = self.collection.query(
            query_texts=[query],
            n_results=k,
            where={"level": level}
        )

        if not results or not results.get("documents"):
            return []

        docs = []
        for idx, content in enumerate(results["documents"][0]):
            distance = results["distances"][0][idx]
            similarity = 1 - distance  # cosine similarity

            if similarity >= SIMILARITY_THRESHOLD:
                docs.append({
                    "content": content,
                    "score": round(similarity, 3),
                    "level": results["metadatas"][0][idx]["level"],
                    "topic": results["metadatas"][0][idx]["topic"]
                })

        docs.sort(key=lambda x: x["score"], reverse=True)

        print(
            f"✓ RAG search → {len(docs)} strong matches "
            f"(threshold={SIMILARITY_THRESHOLD})"
        )

        return docs'''

