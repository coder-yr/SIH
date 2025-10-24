"""
NLP Service for text analysis using optional spaCy/transformers and NLTK.
This service provides utilities for document analysis, including:
- Entity extraction
- Keyword extraction
- Text summarization
- Sentiment analysis
- Topic detection

Lightweight mode: Set environment variable LIGHTWEIGHT_NLP=1 to skip importing
heavy native dependencies (spaCy/transformers/torch). In lightweight mode, the
service uses regex/NLTK fallbacks so the API remains responsive without C/C++
extensions that can crash on some Windows setups.
"""
import os
from typing import Dict, List, Any, Optional, Tuple
import logging
import re

# Enable lightweight mode to avoid importing heavy native deps by default
LIGHTWEIGHT_NLP = str(os.environ.get("LIGHTWEIGHT_NLP", "0")).lower() in ("1", "true", "yes")

# Optional imports guarded to prevent C-level crashes on Windows when libs are missing
spacy = None  # type: ignore
Matcher = None  # type: ignore
if not LIGHTWEIGHT_NLP:
    try:  # pragma: no cover - optional heavy dependency
        import spacy  # type: ignore
        from spacy.matcher import Matcher  # type: ignore
    except Exception as _e:  # keep running without spaCy
        spacy = None  # type: ignore
        Matcher = None  # type: ignore

import nltk
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize
from nltk.sentiment.vader import SentimentIntensityAnalyzer
try:
    if not LIGHTWEIGHT_NLP:
        from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification  # type: ignore
    else:
        pipeline = AutoTokenizer = AutoModelForSequenceClassification = None  # type: ignore
except Exception:
    pipeline = AutoTokenizer = AutoModelForSequenceClassification = None  # type: ignore
from app.core.config import settings

# Configure logging
logger = logging.getLogger(__name__)

# Initialize NLP components with robust fallbacks
try:
    # Download necessary NLTK data (pure-Python, safe in lightweight mode)
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('vader_lexicon', quiet=True)

    # Initialize sentiment analyzer
    sentiment_analyzer = SentimentIntensityAnalyzer()

    # Initialize spaCy only if available and not in lightweight mode
    nlp = None
    if not LIGHTWEIGHT_NLP and spacy is not None:  # type: ignore
        try:
            nlp = spacy.load("en_core_web_sm")  # type: ignore[attr-defined]
        except Exception:
            # Don't attempt network download on servers without internet; stay in fallback mode
            nlp = None

    # Initialize HuggingFace models only if transformers imported and not lightweight
    topic_classifier = None
    summarizer = None
    if not LIGHTWEIGHT_NLP and pipeline and AutoTokenizer and AutoModelForSequenceClassification:
        try:
            os.environ['TRANSFORMERS_CACHE'] = settings.HUGGINGFACE_CACHE_DIR
            tokenizer = AutoTokenizer.from_pretrained(
                "facebook/bart-large-mnli", cache_dir=settings.HUGGINGFACE_CACHE_DIR
            )
            model = AutoModelForSequenceClassification.from_pretrained(
                "facebook/bart-large-mnli", cache_dir=settings.HUGGINGFACE_CACHE_DIR
            )
            topic_classifier = pipeline("zero-shot-classification", model=model, tokenizer=tokenizer)
        except Exception as e:
            logger.warning(f"Could not load topic classification model: {str(e)}")
            topic_classifier = None
        try:
            summarizer = pipeline("summarization", model="facebook/bart-large-cnn", cache_dir=settings.HUGGINGFACE_CACHE_DIR)
        except Exception as e:
            logger.warning(f"Could not load summarization model: {str(e)}")
            summarizer = None
except Exception as e:
    logger.error(f"Error initializing NLP components: {str(e)}")
    nlp = None
    sentiment_analyzer = None
    topic_classifier = None
    summarizer = None


class NLPService:
    """Service for natural language processing tasks"""
    
    def __init__(self):
        self.nlp = nlp
        self.sentiment_analyzer = sentiment_analyzer
        self.topic_classifier = topic_classifier
        self.summarizer = summarizer
        
        # List of stopwords for keyword extraction
        try:
            self.stop_words = set(stopwords.words('english'))
        except LookupError:
            logger.warning("NLTK stopwords corpus not available – proceeding without stopword filtering")
            self.stop_words = set()
        
        # DPR-specific entities and patterns
        self.project_sections = [
            "executive summary", "introduction", "background", "objectives", 
            "scope", "methodology", "technical specification", "budget", 
            "financial analysis", "roi", "timeline", "implementation plan",
            "risk assessment", "environmental impact", "compliance", 
            "sustainability", "conclusion", "recommendations", "appendix"
        ]
        
        # Financial-specific patterns
        self.financial_patterns = [
            [{"LIKE_NUM": True}, {"TEXT": {"REGEX": "(?i)crore|lakh|million|billion"}}],
            [{"TEXT": {"REGEX": "(?i)rs\\.?|inr|₹"}}, {"LIKE_NUM": True}],
            [{"TEXT": {"REGEX": "(?i)budget|cost|expense|funding|investment"}}],
            [{"TEXT": {"REGEX": "(?i)roi|return|profit|revenue|income"}}]
        ]
        
        # Technical-specific patterns
        self.technical_patterns = [
            [{"TEXT": {"REGEX": "(?i)specification|requirement|standard|protocol"}}],
            [{"TEXT": {"REGEX": "(?i)system|infrastructure|architecture|design"}}],
            [{"TEXT": {"REGEX": "(?i)technology|software|hardware|equipment"}}]
        ]
        
        # Risk-specific patterns
        self.risk_patterns = [
            [{"TEXT": {"REGEX": "(?i)risk|issue|challenge|problem|concern"}}],
            [{"TEXT": {"REGEX": "(?i)delay|failure|dependency|constraint"}}],
            [{"TEXT": {"REGEX": "(?i)mitigation|contingency|alternative"}}]
        ]
        
        # Initialize matchers
        if self.nlp and Matcher is not None:
            self.financial_matcher = Matcher(self.nlp.vocab)  # type: ignore[call-arg]
            self.technical_matcher = Matcher(self.nlp.vocab)  # type: ignore[call-arg]
            self.risk_matcher = Matcher(self.nlp.vocab)  # type: ignore[call-arg]
            
            # Add patterns to matchers
            for i, pattern in enumerate(self.financial_patterns):
                self.financial_matcher.add(f"FINANCIAL_{i}", [pattern])
            for i, pattern in enumerate(self.technical_patterns):
                self.technical_matcher.add(f"TECHNICAL_{i}", [pattern])
            for i, pattern in enumerate(self.risk_patterns):
                self.risk_matcher.add(f"RISK_{i}", [pattern])

    async def analyze_document(self, text: str) -> Dict[str, Any]:
        """
        Perform comprehensive analysis on document text
        
        Args:
            text: Document text content
            
        Returns:
            Dictionary with analysis results
        """
        if not text or not self.nlp:
            logger.warning("No text provided or NLP components not initialized")
            return {
                "error": "Unable to analyze text",
                "keywords": [],
                "summary": "",
                "sections": {},
                "entities": [],
                "sentiment": {},
                "topics": [],
                "financial_mentions": [],
                "technical_mentions": [],
                "risk_mentions": []
            }
            
        # Process text with spaCy
        logger.info(f"Processing document text ({len(text)} characters)")
        doc = self.nlp(text[:100000])  # Limit text length to avoid memory issues
        
        # Analyze document
        try:
            # Get keywords
            keywords = self.extract_keywords(doc)
            
            # Generate summary
            summary = await self.summarize_text(text)
            
            # Extract sections
            sections = self.detect_sections(text)
            
            # Extract named entities
            entities = self.extract_entities(doc)
            
            # Analyze sentiment
            sentiment = self.analyze_sentiment(text)
            
            # Detect topics
            topics = await self.detect_topics(text)
            
            # Extract financial, technical, and risk mentions
            financial_mentions = self.extract_pattern_matches(doc, self.financial_matcher)
            technical_mentions = self.extract_pattern_matches(doc, self.technical_matcher)
            risk_mentions = self.extract_pattern_matches(doc, self.risk_matcher)
            
            return {
                "keywords": keywords,
                "summary": summary,
                "sections": sections,
                "entities": entities,
                "sentiment": sentiment,
                "topics": topics,
                "financial_mentions": financial_mentions,
                "technical_mentions": technical_mentions,
                "risk_mentions": risk_mentions
            }
            
        except Exception as e:
            logger.error(f"Error analyzing document: {str(e)}", exc_info=True)
            return {
                "error": f"Error analyzing document: {str(e)}",
                "keywords": [],
                "summary": "",
                "sections": {},
                "entities": [],
                "sentiment": {},
                "topics": [],
                "financial_mentions": [],
                "technical_mentions": [],
                "risk_mentions": []
            }
    
    def extract_keywords(self, doc) -> List[str]:
        """Extract important keywords from document"""
        keywords = []
        
        # Extract keywords based on POS and stopwords filtering
        for token in doc:
            if (token.pos_ in ['NOUN', 'PROPN', 'ADJ'] and 
                not token.is_stop and 
                token.lemma_.lower() not in self.stop_words and
                len(token.text) > 2):
                keywords.append(token.lemma_)
                
        # Count occurrences and sort by frequency
        keyword_freq = {}
        for kw in keywords:
            if kw.lower() in keyword_freq:
                keyword_freq[kw.lower()] += 1
            else:
                keyword_freq[kw.lower()] = 1
                
        # Return top keywords
        sorted_keywords = sorted(keyword_freq.items(), key=lambda x: x[1], reverse=True)
        return [kw for kw, _ in sorted_keywords[:20]]  # Return top 20 keywords
    
    async def summarize_text(self, text: str) -> str:
        """Generate a summary of the text"""
        if not text or not self.summarizer:
            return ""
            
        try:
            # Split text into smaller chunks to avoid token limit
            chunks = self._split_into_chunks(text, max_length=1000)
            summaries = []
            
            for chunk in chunks:
                if len(chunk) < 50:  # Skip very short chunks
                    continue
                    
                result = self.summarizer(chunk, 
                                        max_length=100, 
                                        min_length=30, 
                                        do_sample=False)
                                        
                if result and len(result) > 0:
                    summaries.append(result[0]['summary_text'])
                    
            # Combine summaries
            final_summary = " ".join(summaries)
            return final_summary
            
        except Exception as e:
            logger.error(f"Error summarizing text: {str(e)}")
            return ""
    
    def detect_language(self, text: str) -> str:
        if not text:
            return "en"
        for ch in text:
            o = ord(ch)
            if 0x0900 <= o <= 0x097F:
                return "hi"
            if 0x0980 <= o <= 0x09FF:
                return "as"
        try:
            from langdetect import detect  # type: ignore
            lang = detect(text)
            if lang in ("hi", "as", "bn", "en"):
                if lang == "bn":
                    return "as"
                return lang
        except Exception:
            pass
        return "en"
    
    def detect_sections(self, text: str) -> Dict[str, str]:
        sections: Dict[str, str] = {}

        if not text or len(text) < 50:
            return sections

        lang = self.detect_language(text)

        aliases: Dict[str, List[str]] = {
            "executive summary": ["executive summary", "summary", "सारांश", "সাৰাংশ"],
            "introduction": ["introduction", "project background", "परिचय", "पृष्ठभूमि", "পৰিচয়"],
            "project title": ["project title", "title", "शीर्षक", "শীৰ্ষক"],
            "project description": ["project description", "project overview", "overview", "परियोजना विवरण", "প্ৰকল্প বিৱৰণ"],
            "objectives": ["objectives", "objective", "goals", "उद्देश्य", "लक्ष्य", "উদ্দেশ্য", "লক্ষ্য"],
            "scope": ["scope of work", "scope", "कार्य का दायरा", "কাৰ্যক্ষেত্ৰ"],
            "methodology": ["methodology", "implementation plan", "विधि", "পদ্ধতি", "কাৰ্যন্বয়ন পরিকল্পনা"],
            "technical specification": ["technical specification", "technical specifications", "technical details", "specifications"],
            "budget": ["budget", "financial", "cost estimate", "cost estimates", "बजट", "ব্যয়", "বাজেট"],
            "timeline": ["timeline", "schedule", "implementation schedule", "समयरेखा", "সময়সূচী"],
            "risk assessment": ["risk analysis", "risk assessment", "जोखिम मूल्यांकन", "ঝুঁকি মূল্যায়ন", "ঝুঁকিৰ মূল্যায়ন"],
            "environmental impact": ["environmental impact", "eia", "पर्यावरणीय प्रभाव", "পৰিবেশগত প্ৰভাৱ"],
            "compliance": ["compliance", "regulatory", "compliance statement", "अनुपालन", "बিধান"],
            "social & economic benefits": ["social & economic benefits", "social and economic benefits", "benefits", "सामाजिक एवं आर्थिक लाभ", "সামাজিক আৰু আৰ্থিক লাভ"],
            "conclusion": ["conclusion", "recommendation", "उपसंहार", "উপসংহাৰ"],
            "appendix": ["appendix", "annexure", "annexures", "परिशिष्ट", "পরিশিষ্ট"],
        }

        patterns: List[Tuple[str, re.Pattern]] = []
        for canon, names in aliases.items():
            for name in names:
                pat = re.compile(rf"(?im)^\s*[\dA-Za-z\)\(\.\-]*\s*{re.escape(name)}\b.*$")
                patterns.append((canon, pat))

        hits: List[Tuple[int, str]] = []
        for canon, pat in patterns:
            for m in pat.finditer(text):
                start = m.start()
                hits.append((start, canon))

        if not hits:
            return sections

        hits.sort(key=lambda x: x[0])
        uniq: List[Tuple[int, str]] = []
        seen = set()
        for pos, canon in hits:
            if canon in seen:
                continue
            seen.add(canon)
            uniq.append((pos, canon))

        for i, (start, canon) in enumerate(uniq):
            end = uniq[i + 1][0] if i + 1 < len(uniq) else len(text)
            content = text[start:end].strip()
            # Trim the heading line itself
            nl = content.find("\n")
            if nl != -1:
                content = content[nl + 1 :].strip()
            sections[canon] = content

        return sections
    
    def extract_entities(self, doc) -> List[Dict[str, str]]:
        """Extract named entities from document"""
        entities = []
        
        for ent in doc.ents:
            entities.append({
                "text": ent.text,
                "label": ent.label_,
                "start": ent.start_char,
                "end": ent.end_char
            })
            
        return entities
    
    def analyze_sentiment(self, text: str) -> Dict[str, float]:
        """
        Analyze sentiment of text using VADER
        
        Returns:
            Dictionary with sentiment scores
        """
        if not text or not self.sentiment_analyzer:
            return {"positive": 0, "neutral": 0, "negative": 0, "compound": 0}
        
        # Split text into sentences
        try:
            sentences = sent_tokenize(text[:10000])  # Limit to first 10K chars
        except LookupError:
            logger.warning("NLTK punkt tokenizer not available – skipping sentiment analysis")
            return {"positive": 0, "neutral": 0, "negative": 0, "compound": 0}
        
        if not sentences:
            return {"positive": 0, "neutral": 0, "negative": 0, "compound": 0}
        
        # Analyze sentiment for each sentence
        total_pos = 0
        total_neu = 0
        total_neg = 0
        total_compound = 0
        
        for sentence in sentences:
            scores = self.sentiment_analyzer.polarity_scores(sentence)
            total_pos += scores['pos']
            total_neu += scores['neu']
            total_neg += scores['neg']
            total_compound += scores['compound']
        
        # Calculate average scores
        num_sentences = len(sentences)
        return {
            "positive": total_pos / num_sentences,
            "neutral": total_neu / num_sentences,
            "negative": total_neg / num_sentences,
            "compound": total_compound / num_sentences
        }
    
    async def detect_topics(self, text: str) -> List[Dict[str, float]]:
        """
        Detect topics in text using zero-shot classification
        
        Returns:
            List of topics with confidence scores
        """
        if not text or not self.topic_classifier:
            return []
            
        try:
            # Define candidate topics relevant for DPR documents
            candidate_topics = [
                "technical feasibility",
                "financial viability", 
                "environmental impact",
                "social impact",
                "infrastructure development",
                "project management",
                "risk assessment",
                "regulatory compliance",
                "sustainability",
                "economic benefits"
            ]
            
            # Use a subset of text for topic detection
            sample_text = text[:5000]  # Use first 5000 chars
            
            # Classify text against candidate topics
            result = self.topic_classifier(
                sample_text, 
                candidate_topics, 
                multi_label=True
            )
            
            # Format results
            topics = []
            for topic, score in zip(result['labels'], result['scores']):
                topics.append({
                    "topic": topic,
                    "confidence": score
                })
                
            return topics
            
        except Exception as e:
            logger.error(f"Error detecting topics: {str(e)}")
            return []
    
    def extract_pattern_matches(self, doc, matcher) -> List[str]:
        """Extract text spans matching patterns defined in matcher"""
        matches = matcher(doc)
        results = []
        
        for match_id, start, end in matches:
            span = doc[start:end]
            results.append(span.text)
            
        return results
    
    def _split_into_chunks(self, text: str, max_length: int = 1000) -> List[str]:
        """Split text into chunks of approximately equal length"""
        if len(text) <= max_length:
            return [text]
            
        # Split by sentences
        try:
            sentences = sent_tokenize(text)
        except LookupError:
            logger.warning("NLTK punkt tokenizer not available – skipping sentence splitting")
            return [text]
        
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) <= max_length:
                current_chunk += " " + sentence
            else:
                chunks.append(current_chunk.strip())
                current_chunk = sentence
                
        # Add the last chunk
        if current_chunk:
            chunks.append(current_chunk.strip())
            
        return chunks
        
    def extract_missing_sections(self, text: str) -> List[str]:
        """Identify which common DPR sections are missing from the document"""
        sections = self.detect_sections(text)
        
        # Check which standard sections are missing
        missing_sections = []
        critical_sections = [
            "executive summary", "introduction", "objectives", "scope", 
            "methodology", "budget", "timeline", "risk assessment"
        ]
        
        for section in critical_sections:
            if section not in sections:
                missing_sections.append(section)
                
        return missing_sections
    
    def assess_technical_feasibility(self, text: str) -> Dict[str, Any]:
        """
        Assess technical feasibility of the project based on text analysis
        
        Returns:
            Dictionary with technical assessment metrics
        """
        if not text or not self.nlp:
            return {
                "score": 0.5,
                "strengths": [],
                "weaknesses": []
            }
            
        doc = self.nlp(text[:50000])  # Limit text length
        
        # Check for technical terms and specifications
        technical_terms = self.extract_pattern_matches(doc, self.technical_matcher)
        
        # Check for specific technical indicators
        has_methodology = bool(re.search(r'(?i)methodology|approach|procedure|process', text))
        has_specifications = bool(re.search(r'(?i)specification|requirement|parameter', text))
        has_standards = bool(re.search(r'(?i)standard|regulation|compliance', text))
        has_resources = bool(re.search(r'(?i)resource|equipment|tool|technology', text))
        
        # Calculate technical score
        indicators = [has_methodology, has_specifications, has_standards, has_resources]
        indicator_score = sum(1 for indicator in indicators if indicator) / len(indicators)
        
        # Adjust score based on number of technical terms found
        term_score = min(1.0, len(technical_terms) / 20)  # Scale up to 20 terms
        
        # Combine scores (weight: 60% indicators, 40% technical terms)
        score = (0.6 * indicator_score) + (0.4 * term_score)
        
        # Identify strengths and weaknesses
        strengths = []
        weaknesses = []
        
        if has_methodology:
            strengths.append("Clear methodology defined")
        else:
            weaknesses.append("Missing detailed methodology")
            
        if has_specifications:
            strengths.append("Technical specifications included")
        else:
            weaknesses.append("Lacking technical specifications")
            
        if has_standards:
            strengths.append("Compliance with standards addressed")
        else:
            weaknesses.append("No reference to technical standards")
            
        if has_resources:
            strengths.append("Required resources identified")
        else:
            weaknesses.append("Resource requirements not specified")
        
        return {
            "score": score,
            "strengths": strengths,
            "weaknesses": weaknesses
        }
    
    def assess_financial_viability(self, text: str) -> Dict[str, Any]:
        """
        Assess financial viability of the project based on text analysis
        
        Returns:
            Dictionary with financial assessment metrics
        """
        if not text or not self.nlp:
            return {
                "score": 0.5,
                "strengths": [],
                "weaknesses": []
            }
            
        doc = self.nlp(text[:50000])  # Limit text length
        
        # Check for financial terms and mentions
        financial_terms = self.extract_pattern_matches(doc, self.financial_matcher)
        
        # Check for specific financial indicators
        has_budget = bool(re.search(r'(?i)budget|cost|expense|expenditure', text))
        has_funding = bool(re.search(r'(?i)funding|financed|investment', text))
        has_roi = bool(re.search(r'(?i)roi|return|profit|revenue|income', text))
        has_timeline = bool(re.search(r'(?i)timeline|schedule|timeframe|duration|period', text))
        
        # Calculate financial score
        indicators = [has_budget, has_funding, has_roi, has_timeline]
        indicator_score = sum(1 for indicator in indicators if indicator) / len(indicators)
        
        # Adjust score based on number of financial terms found
        term_score = min(1.0, len(financial_terms) / 20)  # Scale up to 20 terms
        
        # Combine scores (weight: 70% indicators, 30% financial terms)
        score = (0.7 * indicator_score) + (0.3 * term_score)
        
        # Identify strengths and weaknesses
        strengths = []
        weaknesses = []
        
        if has_budget:
            strengths.append("Budget details included")
        else:
            weaknesses.append("Missing budget breakdown")
            
        if has_funding:
            strengths.append("Funding sources identified")
        else:
            weaknesses.append("Funding sources not specified")
            
        if has_roi:
            strengths.append("Return on investment analyzed")
        else:
            weaknesses.append("No ROI or financial benefits analysis")
            
        if has_timeline:
            strengths.append("Financial timeline provided")
        else:
            weaknesses.append("Missing financial timeline")
        
        return {
            "score": score,
            "strengths": strengths,
            "weaknesses": weaknesses
        }
    
    def assess_environmental_impact(self, text: str) -> Dict[str, Any]:
        if not text:
            return {"score": 0.5, "strengths": [], "weaknesses": []}
        tl = text.lower()
        pos = 0
        if re.search(r"mitigation", tl):
            pos += 1
        if re.search(r"\beia\b|impact assessment", tl):
            pos += 1
        if re.search(r"clearance|consent|approval", tl):
            pos += 1
        if re.search(r"waste management|reuse|recycle|treatment", tl):
            pos += 1
        if re.search(r"sustainab|eco|green", tl):
            pos += 1
        neg = 0
        if re.search(r"deforestation|pollution|emission|discharge|hazardous", tl):
            neg += 1
        if re.search(r"significant impact|adverse impact", tl):
            neg += 1
        score = max(0.0, min(1.0, 0.4 + pos * 0.12 - neg * 0.1))
        strengths: List[str] = []
        weaknesses: List[str] = []
        if "mitigation" in tl:
            strengths.append("Mitigation measures described")
        else:
            weaknesses.append("Mitigation measures not detailed")
        if re.search(r"\beia\b|impact assessment", tl):
            strengths.append("Environmental impact assessment present")
        else:
            weaknesses.append("Missing environmental impact assessment")
        if re.search(r"clearance|consent|approval", tl):
            strengths.append("Regulatory clearances mentioned")
        else:
            weaknesses.append("Regulatory clearances not referenced")
        return {"score": score, "strengths": strengths, "weaknesses": weaknesses}
    
    def assess_risk_factors(self, text: str) -> Dict[str, Any]:
        """
        Assess risk factors in the project based on text analysis
        
        Returns:
            Dictionary with risk assessment metrics
        """
        if not text:
            return {"score": 0.5, "identified_risks": [], "missing_assessments": []}
        if not self.nlp:
            # Lightweight regex-only fallback to vary results without spaCy
            text_low = text.lower()
            signals = [
                (r"risk", 0.1),
                (r"delay|timeline", 0.1),
                (r"budget|cost|overrun", 0.1),
                (r"environment|ecology|pollution", 0.1),
                (r"compliance|regulatory|legal", 0.1),
                (r"mitigation|contingency|alternative", -0.15),
            ]
            base = 0.4
            for pat, delta in signals:
                if re.search(pat, text_low):
                    base += delta
            score = max(0.0, min(1.0, base))
            identified = []
            missing = []
            buckets = [
                (r"technical|implementation", "Technical risks"),
                (r"financial|budget|cost", "Financial risks"),
                (r"schedule|timeline|delay", "Schedule risks"),
                (r"environment|ecology|pollution", "Environmental risks"),
                (r"stakeholder|community|social", "Social/stakeholder risks"),
                (r"regulatory|compliance|legal", "Regulatory/compliance risks"),
            ]
            for pat, name in buckets:
                if re.search(pat, text_low):
                    identified.append(name)
                else:
                    missing.append(name)
            return {
                "score": score,
                "identified_risks": identified,
                "missing_assessments": missing,
                "has_mitigation": bool(re.search(r"mitigation|contingency|alternative", text_low)),
            }
            
        doc = self.nlp(text[:50000])  # Limit text length
        
        # Check for risk terms and mentions
        risk_terms = self.extract_pattern_matches(doc, self.risk_matcher)
        
        # Check for specific risk categories (broadened to capture mentions without 'risk')
        has_technical_risk = bool(re.search(r'(?i)technical(\s+implementation)?|implementation\s+risk|technology', text))
        has_financial_risk = bool(re.search(r'(?i)financial|budget(\s+overrun|\s+over\s*budget)?|cost(\s+overrun)?', text))
        has_schedule_risk = bool(re.search(r'(?i)schedule|timeline|delay|deadline', text))
        has_environmental_risk = bool(re.search(r'(?i)environment(al)?|ecolog(y|ical)|impact\s+assessment', text))
        has_social_risk = bool(re.search(r'(?i)social|community|stakeholder', text))
        has_regulatory_risk = bool(re.search(r'(?i)regulatory|compliance|legal', text))
        
        # Check for mitigation strategies
        has_mitigation = bool(re.search(r'(?i)mitigation|contingency|prevention|alternative', text))
        
        # Calculate risk score (higher score = higher risk)
        risk_categories = [has_technical_risk, has_financial_risk, has_schedule_risk, 
                           has_environmental_risk, has_social_risk, has_regulatory_risk]
        
        identified_categories = sum(1 for category in risk_categories if category)
        
        # If risks are identified but no mitigation, increase risk score
        if identified_categories > 0 and not has_mitigation:
            risk_score = 0.7  # High risk without mitigation
        elif identified_categories > 0 and has_mitigation:
            risk_score = 0.4  # Medium risk with mitigation
        else:
            risk_score = 0.6  # Default risk if no risks explicitly mentioned
        
        # Identify mentioned and missing risk assessments
        identified_risks = []
        missing_assessments = []
        
        risk_mapping = {
            has_technical_risk: "Technical risks",
            has_financial_risk: "Financial risks",
            has_schedule_risk: "Schedule risks",
            has_environmental_risk: "Environmental risks",
            has_social_risk: "Social/stakeholder risks", 
            has_regulatory_risk: "Regulatory/compliance risks"
        }
        
        for has_risk, risk_name in risk_mapping.items():
            if has_risk:
                identified_risks.append(risk_name)
            else:
                missing_assessments.append(risk_name)
        
        return {
            "score": risk_score,
            "identified_risks": identified_risks,
            "missing_assessments": missing_assessments,
            "has_mitigation": has_mitigation
        }

    

    def detect_inconsistencies(self, text: str) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        if not text:
            return results
        t = text.lower()
        amt: Optional[float] = None
        m = re.search(r"([\d.,]+)\s*(crore|cr|lakh|lac|million|billion)", t)
        if m:
            try:
                val = float(m.group(1).replace(",", ""))
            except Exception:
                val = None
            unit = m.group(2) if m else None
            mult = 1.0
            if unit in ("crore", "cr"):
                mult = 1e7
            elif unit in ("lakh", "lac"):
                mult = 1e5
            elif unit == "million":
                mult = 1e6
            elif unit == "billion":
                mult = 1e9
            if val is not None:
                amt = val * mult
        else:
            m2 = re.search(r"(?:rs\.?|inr|₹)\s*([\d,]+(?:\.\d+)?)", t)
            if m2:
                try:
                    amt = float(m2.group(1).replace(",", ""))
                except Exception:
                    amt = None
        months: Optional[int] = None
        mt = re.search(r"(\d{1,3})\s*(months?|mos?|mths?|month)", t)
        if mt:
            try:
                months = int(mt.group(1))
            except Exception:
                months = None
        manpower: Optional[int] = None
        mm = re.search(r"(\d{1,4})\s*(workers?|labou?rers?|engineers?)", t)
        if mm:
            try:
                manpower = int(mm.group(1))
            except Exception:
                manpower = None
        if amt is not None and months is not None and amt >= 5e8 and months <= 6:
            results.append({"type": "budget_timeline_mismatch", "severity": "high", "message": "High budget with very short timeline"})
        if amt is not None and not re.search(r"breakdown|itemized|boq|bill of quantities|line[- ]?item", t):
            results.append({"type": "budget_breakdown_missing", "severity": "medium", "message": "Budget mentioned without itemized breakdown"})
        if months is None and re.search(r"timeline|schedule|duration", t):
            results.append({"type": "timeline_missing", "severity": "medium", "message": "Timeline referenced but no explicit duration found"})
        if manpower is not None and months is not None and amt is not None and manpower < 10 and months < 6 and amt > 1e8:
            results.append({"type": "resource_underallocation", "severity": "medium", "message": "Low manpower vs budget and timeline"})
        return results