"""
Semantic similarity service using Sentence Transformers
Helps find similar resolved doubts for new questions
"""

from sentence_transformers import SentenceTransformer, util
import numpy as np
from typing import List, Tuple
import torch

# Load pre-trained model
MODEL_NAME = "all-MiniLM-L6-v2"
model = SentenceTransformer(MODEL_NAME)


class SimilarityService:
    """Service for finding semantically similar questions"""
    
    @staticmethod
    def get_question_embedding(text: str) -> np.ndarray:
        """
        Get embedding for a question
        
        Args:
            text: Question text
            
        Returns:
            Embedding vector
        """
        embedding = model.encode(text, convert_to_tensor=False)
        return embedding
    
    @staticmethod
    def find_similar_questions(
        new_question: str,
        resolved_doubts: List[dict],
        top_k: int = 3,
        threshold: float = 0.3
    ) -> List[dict]:
        """
        Find semantically similar questions from resolved doubts
        
        Args:
            new_question: The new question text
            resolved_doubts: List of dicts with 'id', 'question', 'answer', 'subject', 'topic'
            top_k: Number of similar questions to return
            threshold: Minimum similarity score threshold
            
        Returns:
            List of similar questions sorted by similarity score
        """
        if not resolved_doubts:
            return []
        
        try:
            # Get embedding for new question
            new_embedding = model.encode(new_question, convert_to_tensor=True)
            
            # Get embeddings for all resolved questions
            resolved_questions = [doubt['question'] for doubt in resolved_doubts]
            existing_embeddings = model.encode(resolved_questions, convert_to_tensor=True)
            
            # Calculate similarity
            similarities = util.pytorch_cos_sim(new_embedding, existing_embeddings)[0]
            similarities = similarities.cpu()
            
            # Get top k similar
            top_results = torch.topk(similarities, min(top_k, len(similarities)))
            scores = top_results[0].numpy()
            indices = top_results[1].numpy()
            
            # Filter by threshold and prepare results
            results = []
            for score, idx in zip(scores, indices):
                if score >= threshold:
                    doubt = resolved_doubts[idx]
                    results.append({
                        'doubt_id': doubt['id'],
                        'question': doubt['question'],
                        'subject': doubt['subject'],
                        'topic': doubt['topic'],
                        'answer': doubt.get('answer'),
                        'similarity_score': float(score)
                    })
            
            return results
        
        except Exception as e:
            print(f"Error in similarity calculation: {str(e)}")
            return []
    
    @staticmethod
    def batch_similarity(
        texts: List[str],
        reference_texts: List[str]
    ) -> np.ndarray:
        """
        Calculate similarity between multiple text pairs
        
        Args:
            texts: List of texts
            reference_texts: List of reference texts
            
        Returns:
            Similarity matrix
        """
        embeddings1 = model.encode(texts, convert_to_tensor=True)
        embeddings2 = model.encode(reference_texts, convert_to_tensor=True)
        
        similarity_matrix = util.pytorch_cos_sim(embeddings1, embeddings2)
        return similarity_matrix.cpu().numpy()
