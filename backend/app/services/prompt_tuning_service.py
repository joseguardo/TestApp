"""Service for autonomous prompt tuning based on user feedback."""
import sys
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

# Add tools to path
tools_path = Path(__file__).parent.parent.parent.parent.parent / "tools" / "src"
sys.path.insert(0, str(tools_path))

from tools.openai.responses.client import ResponsesClient
from tools.languageDetection.detector import LanguageDetector


class PromptTuningService:
    """Service for refining prompts based on user feedback."""

    def __init__(self):
        self.client = ResponsesClient()
        self.language_detector = LanguageDetector()

        # Multi-language meta-prompt templates
        self.meta_prompt_templates = {
            'en': """You are an expert prompt engineer. Your task is to refine a prompt based on user feedback about AI-generated content.

**Context:**
- Field Name: {field_name}
- Field Description: {field_description}
- Field Example: {field_example}

**Original Prompt:**
{original_prompt}

**Generated Content:**
{generated_content}

**User Feedback:**
{feedback_section}

**Your Task:**
1. Analyze why the generated content didn't meet expectations based on the feedback
2. Identify specific issues (tone, length, detail level, accuracy, format, style, etc.)
3. Create an improved prompt that addresses these issues
4. The improved prompt should:
   - Be more specific about requirements
   - Include clear instructions about tone, length, and format
   - Address the user's feedback directly
   - Maintain the core purpose of the original prompt

**IMPORTANT:** Provide ONLY the refined prompt text as your response. Do not include explanations, markdown formatting, or any other text. Just the pure prompt that will be used for generation.
""",
            'es': """Eres un ingeniero de prompts experto. Tu tarea es refinar un prompt basándote en la retroalimentación del usuario sobre contenido generado por IA.

**Contexto:**
- Nombre del Campo: {field_name}
- Descripción del Campo: {field_description}
- Ejemplo del Campo: {field_example}

**Prompt Original:**
{original_prompt}

**Contenido Generado:**
{generated_content}

**Retroalimentación del Usuario:**
{feedback_section}

**Tu Tarea:**
1. Analiza por qué el contenido generado no cumplió las expectativas según la retroalimentación
2. Identifica problemas específicos (tono, longitud, nivel de detalle, precisión, formato, estilo, etc.)
3. Crea un prompt mejorado que aborde estos problemas
4. El prompt mejorado debe:
   - Ser más específico sobre los requisitos
   - Incluir instrucciones claras sobre tono, longitud y formato
   - Abordar directamente la retroalimentación del usuario
   - Mantener el propósito principal del prompt original

**IMPORTANTE:** Proporciona SOLO el texto del prompt refinado como respuesta. No incluyas explicaciones, formato markdown ni ningún otro texto. Solo el prompt puro que se utilizará para la generación.
""",
            'de': """Du bist ein Experte für Prompt-Engineering. Deine Aufgabe ist es, einen Prompt basierend auf Benutzerfeedback zu KI-generiertem Inhalt zu verfeinern.

**Kontext:**
- Feldname: {field_name}
- Feldbeschreibung: {field_description}
- Feldbeispiel: {field_example}

**Original-Prompt:**
{original_prompt}

**Generierter Inhalt:**
{generated_content}

**Benutzerfeedback:**
{feedback_section}

**Deine Aufgabe:**
1. Analysiere, warum der generierte Inhalt die Erwartungen basierend auf dem Feedback nicht erfüllt hat
2. Identifiziere spezifische Probleme (Ton, Länge, Detailgrad, Genauigkeit, Format, Stil usw.)
3. Erstelle einen verbesserten Prompt, der diese Probleme adressiert
4. Der verbesserte Prompt sollte:
   - Spezifischer bezüglich der Anforderungen sein
   - Klare Anweisungen zu Ton, Länge und Format enthalten
   - Das Benutzerfeedback direkt adressieren
   - Den Kernzweck des ursprünglichen Prompts beibehalten

**WICHTIG:** Gib NUR den verfeinerten Prompt-Text als Antwort. Füge keine Erklärungen, Markdown-Formatierung oder anderen Text hinzu. Nur den reinen Prompt, der für die Generierung verwendet wird.
""",
            'fr': """Vous êtes un expert en ingénierie de prompts. Votre tâche consiste à affiner un prompt en vous basant sur les retours d'utilisateur concernant du contenu généré par IA.

**Contexte:**
- Nom du Champ: {field_name}
- Description du Champ: {field_description}
- Exemple du Champ: {field_example}

**Prompt Original:**
{original_prompt}

**Contenu Généré:**
{generated_content}

**Retours de l'Utilisateur:**
{feedback_section}

**Votre Tâche:**
1. Analysez pourquoi le contenu généré n'a pas répondu aux attentes selon les retours
2. Identifiez les problèmes spécifiques (ton, longueur, niveau de détail, précision, format, style, etc.)
3. Créez un prompt amélioré qui répond à ces problèmes
4. Le prompt amélioré devrait:
   - Être plus spécifique sur les exigences
   - Inclure des instructions claires sur le ton, la longueur et le format
   - Répondre directement aux retours de l'utilisateur
   - Maintenir l'objectif principal du prompt original

**IMPORTANT:** Fournissez UNIQUEMENT le texte du prompt affiné en réponse. N'incluez pas d'explications, de formatage markdown ou tout autre texte. Juste le prompt pur qui sera utilisé pour la génération.
""",
            'it': """Sei un esperto di prompt engineering. Il tuo compito è perfezionare un prompt basandoti sul feedback dell'utente riguardo a contenuti generati dall'IA.

**Contesto:**
- Nome del Campo: {field_name}
- Descrizione del Campo: {field_description}
- Esempio del Campo: {field_example}

**Prompt Originale:**
{original_prompt}

**Contenuto Generato:**
{generated_content}

**Feedback dell'Utente:**
{feedback_section}

**Il Tuo Compito:**
1. Analizza perché il contenuto generato non ha soddisfatto le aspettative in base al feedback
2. Identifica problemi specifici (tono, lunghezza, livello di dettaglio, accuratezza, formato, stile, ecc.)
3. Crea un prompt migliorato che affronti questi problemi
4. Il prompt migliorato dovrebbe:
   - Essere più specifico sui requisiti
   - Includere istruzioni chiare su tono, lunghezza e formato
   - Affrontare direttamente il feedback dell'utente
   - Mantenere lo scopo principale del prompt originale

**IMPORTANTE:** Fornisci SOLO il testo del prompt perfezionato come risposta. Non includere spiegazioni, formattazione markdown o altro testo. Solo il prompt puro che verrà utilizzato per la generazione.
"""
        }

        # Multi-language feedback labels
        self.feedback_labels = {
            'en': {
                'rating': 'Rating',
                'positive': 'Positive',
                'negative': 'Negative',
                'comments': 'User Comments',
                'no_feedback': 'No specific feedback provided. Improve clarity and specificity.'
            },
            'es': {
                'rating': 'Valoración',
                'positive': 'Positiva',
                'negative': 'Negativa',
                'comments': 'Comentarios del Usuario',
                'no_feedback': 'No se proporcionó retroalimentación específica. Mejorar claridad y especificidad.'
            },
            'de': {
                'rating': 'Bewertung',
                'positive': 'Positiv',
                'negative': 'Negativ',
                'comments': 'Benutzerkommentare',
                'no_feedback': 'Kein spezifisches Feedback bereitgestellt. Klarheit und Spezifität verbessern.'
            },
            'fr': {
                'rating': 'Évaluation',
                'positive': 'Positive',
                'negative': 'Négative',
                'comments': 'Commentaires de l\'Utilisateur',
                'no_feedback': 'Aucun retour spécifique fourni. Améliorer la clarté et la spécificité.'
            },
            'it': {
                'rating': 'Valutazione',
                'positive': 'Positiva',
                'negative': 'Negativa',
                'comments': 'Commenti dell\'Utente',
                'no_feedback': 'Nessun feedback specifico fornito. Migliorare chiarezza e specificità.'
            }
        }

    def _detect_language(self, text: str) -> str:
        """
        Detect language from text using LanguageDetector.

        Args:
            text: Combined text from prompt and feedback

        Returns:
            ISO 639-1 language code ('en', 'es', 'de', 'fr', 'it')
            Defaults to 'en' on error or unsupported language
        """
        if not text or not text.strip():
            return 'en'

        try:
            # Detect language using the LanguageDetector
            detected = self.language_detector._detect_language_from_text(text)

            # Validate it's one of our supported languages
            if detected in ['en', 'es', 'de', 'fr', 'it']:
                return detected
            else:
                # Unsupported language - default to English
                return 'en'
        except (ValueError, ImportError, Exception):
            # Detection failed - default to English
            return 'en'

    def _get_meta_prompt_template(self, language: str) -> str:
        """
        Get meta-prompt template for detected language with fallback to English.

        Args:
            language: ISO 639-1 language code

        Returns:
            Meta-prompt template string
        """
        return self.meta_prompt_templates.get(language, self.meta_prompt_templates['en'])

    def _format_feedback_section(
        self,
        rating: Optional[str],
        feedback_text: Optional[str],
        language: str = 'en'
    ) -> str:
        """
        Format the feedback section of the meta-prompt with language-specific labels.

        Args:
            rating: User rating ("positive" or "negative")
            feedback_text: Optional user feedback text
            language: ISO 639-1 language code for labels

        Returns:
            Formatted feedback section string
        """
        # Get labels for the specified language, fallback to English
        labels = self.feedback_labels.get(language, self.feedback_labels['en'])
        parts = []

        if rating:
            sentiment = labels['positive'] if rating == "positive" else labels['negative']
            parts.append(f"{labels['rating']}: {sentiment}")

        if feedback_text and feedback_text.strip():
            parts.append(f"{labels['comments']}: {feedback_text}")

        if not parts:
            parts.append(labels['no_feedback'])

        return "\n".join(parts)

    async def refine_single_prompt(
        self,
        field_name: str,
        original_prompt: str,
        generated_content: str,
        rating: Optional[str] = None,
        feedback_text: Optional[str] = None,
        field_description: Optional[str] = None,
        field_example: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Refine a single prompt based on feedback.

        Args:
            field_name: Name of the field
            original_prompt: The original prompt used
            generated_content: The content that was generated
            rating: User rating ("positive" or "negative")
            feedback_text: Optional user feedback text
            field_description: Optional field description for context
            field_example: Optional field example for context

        Returns:
            Dict with refined_prompt and metadata
        """
        # Detect language from original prompt and feedback
        combined_text = f"{original_prompt} {feedback_text or ''}"
        detected_language = self._detect_language(combined_text)

        # Get appropriate template for detected language
        template = self._get_meta_prompt_template(detected_language)

        # Format feedback section with language-specific labels
        feedback_section = self._format_feedback_section(
            rating,
            feedback_text,
            language=detected_language
        )

        # Build the meta-prompt using the language-specific template
        meta_prompt = template.format(
            field_name=field_name,
            field_description=field_description or "No description provided",
            field_example=field_example or "No example provided",
            original_prompt=original_prompt,
            generated_content=generated_content[:1000],  # Limit content length
            feedback_section=feedback_section
        )

        # Generate refined prompt
        try:
            refined_prompt = await self.client.agenerate(
                input=meta_prompt,
                reasoning_effort="high"
            )

            # Clean up the response (remove quotes, extra whitespace)
            refined_prompt = refined_prompt.strip().strip('"').strip("'")

            return {
                "refined_prompt": refined_prompt,
                "original_prompt": original_prompt,
                "detected_language": detected_language,
                "timestamp": datetime.utcnow().isoformat(),
                "feedback_used": {
                    "rating": rating,
                    "text": feedback_text
                }
            }
        except Exception as e:
            raise Exception(f"Failed to refine prompt for {field_name}: {str(e)}")

    async def refine_multiple_prompts(
        self,
        refinement_requests: List[Dict],
        max_concurrent: int = 5
    ) -> List[Dict]:
        """
        Refine multiple prompts in batch (up to max_concurrent at a time).

        Args:
            refinement_requests: List of dicts with refinement data
            max_concurrent: Maximum number of concurrent refinements (default 5)

        Returns:
            List of refinement results
        """
        import asyncio

        # Limit to max_concurrent
        requests_to_process = refinement_requests[:max_concurrent]

        # Create tasks
        tasks = []
        for req in requests_to_process:
            task = self.refine_single_prompt(
                field_name=req["field_name"],
                original_prompt=req["original_prompt"],
                generated_content=req["generated_content"],
                rating=req.get("rating"),
                feedback_text=req.get("feedback_text"),
                field_description=req.get("field_description"),
                field_example=req.get("field_example")
            )
            tasks.append(task)

        # Execute all tasks concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    "field_name": requests_to_process[i]["field_name"],
                    "status": "failed",
                    "error": str(result)
                })
            else:
                processed_results.append({
                    "field_name": requests_to_process[i]["field_name"],
                    "status": "success",
                    **result
                })

        return processed_results
