"""
Auto-tagging service for questions
Uses keyword-based approach for tagging subjects and topics
"""

from typing import Tuple, List


class TaggingService:
    """Service for auto-tagging questions with subjects and topics"""
    
    # Subject-specific keywords mapping
    SUBJECT_KEYWORDS = {
        "Physics": [
            "force", "motion", "velocity", "acceleration", "energy", 
            "potential", "kinetic", "gravity", "newton", "momentum",
            "friction", "work", "power", "wave", "light", "speed",
            "mass", "weight", "circuit", "current", "voltage", "resistance",
            "magnetic", "field", "pressure", "density", "heat", "temperature"
        ],
        "Mathematics": [
            "equation", "algebra", "calculus", "derivative", "integral",
            "function", "polynomial", "quadratic", "linear", "matrix",
            "vector", "geometry", "trigonometry", "angle", "triangle",
            "circle", "sine", "cosine", "tangent", "limit", "series",
            "probability", "statistics", "mean", "median", "variance",
            "number", "prime", "factor", "ratio", "proportion"
        ],
        "Chemistry": [
            "element", "compound", "atom", "molecule", "bond", "reaction",
            "oxidation", "reduction", "acid", "base", "salt", "pH",
            "solution", "concentration", "molar", "valence", "electronegativity",
            "isotope", "ion", "compound", "organic", "inorganic", "periodic",
            "equilibrium", "kinetics", "thermodynamics", "enthalpy"
        ],
        "Biology": [
            "cell", "organism", "gene", "protein", "dna", "rna",
            "photosynthesis", "respiration", "metabolism", "enzyme",
            "mitochondria", "chloroplast", "evolution", "mutation",
            "reproduction", "ecosytem", "organ", "tissue", "homeostasis",
            "immune", "nervous", "endocrine", "digestive", "circulatory"
        ],
        "History": [
            "war", "revolution", "empire", "kingdom", "civilization",
            "ancient", "medieval", "modern", "century", "dynasty",
            "leader", "king", "queen", "president", "conquest", "invasion",
            "treaty", "alliance", "independence", "colonial", "renaissance"
        ],
        "English": [
            "grammar", "syntax", "vocabulary", "literature", "poetry",
            "novel", "essay", "comprehension", "writing", "reading",
            "sentence", "noun", "verb", "adjective", "adverb", "pronoun",
            "tense", "voice", "mood", "clause", "phrase", "figure"
        ],
        "Commerce": [
            "business", "economics", "trade", "market", "profit", "loss",
            "investment", "stock", "bond", "accounting", "finance", "tax",
            "inflation", "deflation", "supply", "demand", "price", "cost",
            "revenue", "expense", "balance", "sheet", "capital", "asset"
        ]
    }
    
    # Topic keywords (more specific)
    TOPIC_KEYWORDS_PHYSICS = {
        "Newton's Laws": ["newton", "force", "acceleration", "mass", "motion"],
        "Energy": ["energy", "kinetic", "potential", "conservation", "work"],
        "Waves": ["wave", "frequency", "wavelength", "amplitude", "oscillation"],
        "Electricity": ["current", "voltage", "resistance", "circuit", "conductor"],
        "Magnetism": ["magnetic", "field", "pole", "force", "attraction"],
        "Optics": ["light", "lens", "mirror", "refraction", "reflection"]
    }
    
    TOPIC_KEYWORDS_MATH = {
        "Algebra": ["algebra", "equation", "variable", "polynomial", "linear"],
        "Calculus": ["calculus", "derivative", "integral", "limit", "function"],
        "Geometry": ["geometry", "angle", "triangle", "circle", "area", "perimeter"],
        "Trigonometry": ["trigonometry", "sine", "cosine", "tangent", "angle"],
        "Statistics": ["statistics", "probability", "mean", "median", "variance"],
        "Quadratic Equations": ["quadratic", "parabola", "discriminant", "root"]
    }
    
    @staticmethod
    def extract_keywords(text: str) -> List[str]:
        """Extract keywords from text"""
        text = text.lower()
        return text.split()
    
    @staticmethod
    def predict_subject(text: str) -> str:
        """
        Predict subject based on keywords in text
        
        Args:
            text: Question text
            
        Returns:
            Predicted subject or 'General'
        """
        text_lower = text.lower()
        keyword_scores = {}
        
        for subject, keywords in TaggingService.SUBJECT_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            keyword_scores[subject] = score
        
        if not keyword_scores or max(keyword_scores.values()) == 0:
            return "General"
        
        return max(keyword_scores, key=keyword_scores.get)
    
    @staticmethod
    def predict_topic(text: str, subject: str = None) -> str:
        """
        Predict topic based on keywords and subject
        
        Args:
            text: Question text
            subject: Subject (optional, helps narrow down topics)
            
        Returns:
            Predicted topic or 'General'
        """
        text_lower = text.lower()
        
        # Choose appropriate topic keywords based on subject
        if subject == "Physics":
            topic_keywords = TaggingService.TOPIC_KEYWORDS_PHYSICS
        elif subject == "Mathematics":
            topic_keywords = TaggingService.TOPIC_KEYWORDS_MATH
        else:
            return "General"
        
        # Score each topic
        topic_scores = {}
        for topic, keywords in topic_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            topic_scores[topic] = score
        
        if not topic_scores or max(topic_scores.values()) == 0:
            return "General"
        
        return max(topic_scores, key=topic_scores.get)
    
    @staticmethod
    def tag_question(text: str) -> Tuple[str, str]:
        """
        Auto-tag a question with subject and topic
        
        Args:
            text: Question text
            
        Returns:
            Tuple of (subject, topic)
        """
        subject = TaggingService.predict_subject(text)
        topic = TaggingService.predict_topic(text, subject)
        
        return subject, topic
