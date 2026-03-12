"""BERT/RoBERTa-based NLP model for dark pattern text analysis."""

import torch
from typing import Dict, List, Any
import logging
import re

logger = logging.getLogger(__name__)


class NLPModel:
    """NLP model for analyzing text to detect dark pattern language.
    
    Uses a dual approach:
    1. Rule-based regex detection (always available, fast)
    2. Zero-shot classification via HuggingFace pipeline (if model loads)
    
    Note: bert-base-uncased does NOT support zero-shot classification.
    We use 'facebook/bart-large-mnli' or 'cross-encoder/nli-deberta-v3-small' 
    for that. If neither is available, we fall back to rule-based only.
    """
    
    # Dark pattern keywords and phrases
    DARK_PATTERN_INDICATORS = {
        "confirmshaming": [
            r"no,?\s*(?:thanks?|thank\s*you)",
            r"i\s*(?:don[''']?t|do\s*not)\s*want\s*(?:to\s*save|to\s*get|this|the\s*deal|discounts?)",
            r"i\s*prefer\s*(?:paying|to\s*pay)\s*(?:more|full\s*price|extra)",
            r"i[''']?m\s*(?:not\s*interested|ok\s*with\s*paying|fine\s*without)",
            r"no,?\s*i\s*(?:hate|don[''']?t\s*like|prefer\s*not)",
            r"i[''']?ll\s*pass",
            r"continue\s*without\s*(?:saving|discount|premium|offer)",
            r"i\s*don[''']?t\s*(?:like|want|need)\s*(?:saving|savings|deals|offers)",
        ],
        "scarcity": [
            r"only\s*\d+\s*(?:left|remaining|in\s*stock|available)",
            r"limited\s*(?:stock|quantity|supply|availability|edition|seats|spots)",
            r"almost\s*(?:gone|sold\s*out)",
            r"(?:selling|going)\s*(?:fast|quickly|like\s*hot\s*cakes)",
            r"low\s*stock",
            r"few\s*(?:left|remaining|available)",
            r"\d+\s*(?:people|others?|shoppers?)\s*(?:viewing|looking|bought|purchased)",
            r"in\s*high\s*demand",
            r"reserve\s*your\s*(?:spot|seat|place)",
            r"spots?\s*(?:left|remaining|available)",
        ],
        "urgency": [
            r"limited\s*time\s*(?:offer|deal|only)?",
            r"offer\s*ends?\s*(?:soon|today|tonight|midnight|in\s*\d+)",
            r"(?:hurry|act\s*now|don[''']?t\s*miss\s*out|don[''']?t\s*wait)",
            r"last\s*chance",
            r"now\s*or\s*never",
            r"expires?\s*(?:soon|in\s*\d+|today|tonight)",
            r"deal\s*expires?",
            r"sale\s*ends?",
            r"\d+\s*(?:hours?|minutes?|seconds?|days?)\s*(?:only|left|remaining|to\s*go)",
            r"(?:flash|lightning)\s*(?:sale|deal)",
            r"today\s*only",
            r"time\s*is\s*running\s*out",
            r"ending\s*(?:soon|today)",
        ],
        "hidden_costs": [
            r"(?:plus|additional|extra)\s*(?:fees?|charges?|costs?|taxes?|surcharges?)",
            r"(?:shipping|handling|processing|service|booking|convenience)\s*(?:fees?|costs?|charges?)",
            r"taxes?\s*(?:not\s*included|extra|additional|apply|and\s*fees?)",
            r"see\s*(?:terms|t&c|conditions|details|full\s*price)",
            r"subject\s*to\s*(?:fees?|charges?|availability|terms)",
            r"(?:billed|charged)\s*(?:annually|monthly|separately)",
            r"auto(?:matically)?\s*(?:renews?|charged|billed)",
            r"after\s*(?:trial|free\s*period)\s*(?:you['ll]?\s*be\s*charged|billed)",
            r"excludes?\s*(?:taxes?|fees?|shipping)",
        ],
        "forced_action": [
            r"(?:must|required\s*to|need\s*to|have\s*to)\s*(?:sign\s*(?:up|in)|register|subscribe|create\s*account)",
            r"(?:continue|proceed)\s*with\s*(?:facebook|google|apple|social\s*login)",
            r"mandatory\s*(?:sign[- ]?up|registration|subscription)",
            r"create\s*(?:an?\s*)?account\s*to\s*(?:continue|proceed|access)",
            r"login\s*(?:required|to\s*continue)",
            r"by\s*(?:clicking|continuing|using)\s*you\s*agree",
            r"mandatory",
            r"required\s*(?:field|to\s*agree|consent)",
        ],
        "preselection": [
            r"(?:pre[- ]?selected|already\s*(?:checked|selected|opted\s*in))",
            r"(?:subscribe|sign\s*up)?\s*(?:for|to)\s*(?:newsletter|emails?|updates?|marketing|promotional)\s*(?:by\s*default)?",
            r"(?:yes[,!]?\s*i\s*want|i[''']?d\s*like)\s*to\s*receive",
            r"opt[- ]?(?:in|out)\s*(?:by\s*default|automatically)",
            r"default(?:ly)?\s*(?:selected|checked|enrolled|opted)",
            r"(?:automatically\s*enrolled|automatically\s*subscribed)",
            r"uncheck\s*(?:to\s*)?(?:opt\s*out|decline|remove)",
        ],
        "misdirection": [
            r"(?:recommended|suggested|best\s*value|most\s*popular)\s*(?:plan|option|choice)",
            r"(?:free|complimentary)\s*(?:trial|period)\s*then\s*\$?\d",
            r"(?:you[''']?(?:ve|'ve)\s*been\s*selected|you\s*are\s*(?:a\s*)?winner)",
            r"(?:claim|collect)\s*your\s*(?:prize|reward|gift)",
            r"sponsored\s*content",
        ],
        "roach_motel": [
            r"(?:cancel|unsubscribe)\s*(?:anytime|any\s*time)",
            r"(?:auto[- ]?renew|automatic\s*renewal)",
            r"are\s*you\s*sure\s*you\s*want\s*to\s*cancel",
            r"(?:before\s*you\s*go|wait[,!]?\s*don[''']?t\s*(?:go|cancel|leave))",
            r"(?:lose|losing)\s*(?:access|your|all\s*your)\s*(?:data|benefits|savings)",
        ],
    }
    
    # Zero-shot classification models that actually work
    ZERO_SHOT_MODELS = [
        "cross-encoder/nli-deberta-v3-small",  # Smaller, faster
        "facebook/bart-large-mnli",             # Larger, more accurate
    ]
    
    def __init__(self, model_name: str = "bert-base-uncased"):
        """
        Initialize the NLP model.
        
        Args:
            model_name: HuggingFace model name or path
        """
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.classifier = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._use_zero_shot = False
        
        logger.info(f"NLP model initialized on device: {self.device}")
    
    def load_model(self) -> None:
        """Load the NLP model and tokenizer."""
        try:
            logger.info(f"Loading NLP model (configured: {self.model_name})...")
            
            # Try to load a zero-shot classifier
            # bert-base-uncased doesn't support zero-shot, so we try better models
            self._try_load_zero_shot()
            
            if self._use_zero_shot:
                logger.info("✅ NLP model loaded with zero-shot classification")
            else:
                logger.warning("⚠️ Zero-shot classification unavailable — using rule-based detection only")
                logger.info("   (This is fine — rule-based detection is very effective for dark patterns)")
            
            logger.info("✅ NLP model ready")
        except Exception as e:
            logger.error(f"Error loading NLP model: {e}")
            logger.warning("Falling back to rule-based-only NLP detection")
    
    def _try_load_zero_shot(self) -> None:
        """Try to load a zero-shot classification pipeline."""
        try:
            from transformers import pipeline
            
            # If user specified a model that supports zero-shot, try it first
            models_to_try = []
            if self.model_name not in ("bert-base-uncased", "bert-large-uncased"):
                models_to_try.append(self.model_name)
            models_to_try.extend(self.ZERO_SHOT_MODELS)
            
            for model_name in models_to_try:
                try:
                    logger.info(f"  Trying zero-shot model: {model_name}...")
                    self.classifier = pipeline(
                        "zero-shot-classification",
                        model=model_name,
                        device=0 if self.device == "cuda" else -1
                    )
                    self._use_zero_shot = True
                    logger.info(f"  ✅ Loaded: {model_name}")
                    return
                except Exception as e:
                    logger.warning(f"  ❌ Could not load {model_name}: {e}")
                    continue
            
            logger.info("  No zero-shot model available, rule-based only")
        except ImportError:
            logger.warning("  transformers not installed, using rule-based only")
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Analyze text for dark pattern indicators.
        
        Args:
            text: Text to analyze
        
        Returns:
            Dictionary with detected patterns and confidence scores
        """
        if not text or not text.strip():
            return {
                "dark_pattern": "none",
                "confidence": 0.0,
                "indicators": []
            }
        
        # Rule-based detection (always available)
        rule_based_results = self._rule_based_detection(text)
        
        # ML-based detection (if model is loaded)
        ml_based_results = self._ml_based_detection(text)
        
        # Combine results
        combined_results = self._combine_results(rule_based_results, ml_based_results)
        
        logger.debug(f"NLP analysis: '{text[:60]}...' => {combined_results['dark_pattern']} ({combined_results['confidence']:.2f})")
        
        return combined_results
    
    def _rule_based_detection(self, text: str) -> Dict[str, Any]:
        """
        Rule-based pattern detection using regex.
        
        Args:
            text: Text to analyze
        
        Returns:
            Detection results
        """
        text_lower = text.lower()
        detected_patterns = []
        
        for pattern_type, patterns in self.DARK_PATTERN_INDICATORS.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    detected_patterns.append({
                        "type": pattern_type,
                        "pattern": pattern,
                        "confidence": 0.8  # Rule-based confidence
                    })
        
        if detected_patterns:
            # Return the highest confidence pattern
            best_match = max(detected_patterns, key=lambda x: x["confidence"])
            return {
                "dark_pattern": best_match["type"],
                "confidence": best_match["confidence"],
                "indicators": detected_patterns,
                "method": "rule_based"
            }
        
        return {
            "dark_pattern": "none",
            "confidence": 0.0,
            "indicators": [],
            "method": "rule_based"
        }
    
    def _ml_based_detection(self, text: str) -> Dict[str, Any]:
        """
        ML-based pattern detection using zero-shot classification.
        
        Args:
            text: Text to analyze
        
        Returns:
            Detection results
        """
        if not self._use_zero_shot or self.classifier is None:
            return {
                "dark_pattern": "none",
                "confidence": 0.0,
                "method": "ml_based"
            }
        
        try:
            # Define candidate labels
            labels = [
                "confirmshaming",
                "scarcity",
                "urgency",
                "hidden costs",
                "forced action",
                "preselection",
                "neutral content"
            ]
            
            # Run classification
            result = self.classifier(text, labels, multi_label=False)
            
            # Get top prediction
            top_label = result["labels"][0]
            top_score = result["scores"][0]
            
            # Map label to dark pattern type
            pattern_type = top_label.replace(" ", "_") if top_label != "neutral content" else "none"
            
            return {
                "dark_pattern": pattern_type,
                "confidence": float(top_score),
                "method": "ml_based"
            }
        except Exception as e:
            logger.error(f"Error in ML-based detection: {e}")
            return {
                "dark_pattern": "none",
                "confidence": 0.0,
                "method": "ml_based"
            }
    
    def _combine_results(
        self, 
        rule_based: Dict[str, Any], 
        ml_based: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Combine rule-based and ML-based results.
        
        Args:
            rule_based: Rule-based detection results
            ml_based: ML-based detection results
        
        Returns:
            Combined results
        """
        # If rule-based found something with high confidence, prioritize it
        if rule_based["confidence"] >= 0.7:
            return rule_based
        
        # If ML-based has higher confidence, use it
        if ml_based["confidence"] > rule_based["confidence"]:
            return ml_based
        
        # Default to rule-based
        return rule_based if rule_based["confidence"] > 0 else ml_based
    
    def get_explanation(self, dark_pattern: str, text: str) -> str:
        """
        Generate human-readable explanation for detected pattern.
        
        Args:
            dark_pattern: Type of dark pattern
            text: Original text
        
        Returns:
            Explanation string
        """
        explanations = {
            "confirmshaming": f"This text uses guilt-inducing language to manipulate user choice: '{text[:100]}'",
            "scarcity": f"Artificial scarcity messaging to create pressure: '{text[:100]}'",
            "urgency": f"False urgency to rush user decision-making: '{text[:100]}'",
            "hidden_costs": f"Potential hidden fees or costs not clearly disclosed: '{text[:100]}'",
            "forced_action": f"Requires mandatory action that may not be necessary: '{text[:100]}'",
            "preselection": f"Pre-selected option that user may not want: '{text[:100]}'",
            "misdirection": f"Misleading or confusing language: '{text[:100]}'",
            "roach_motel": f"Makes it difficult to cancel or unsubscribe: '{text[:100]}'",
            "none": "No dark pattern detected in this text"
        }
        
        return explanations.get(dark_pattern, "Unknown pattern type")
    
    def unload_model(self) -> None:
        """Unload model from memory."""
        if self.classifier is not None:
            del self.classifier
            self.classifier = None
        if self.model is not None:
            del self.model
            self.model = None
        if self.tokenizer is not None:
            del self.tokenizer
            self.tokenizer = None
        
        self._use_zero_shot = False
        
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        logger.info("NLP model unloaded")
