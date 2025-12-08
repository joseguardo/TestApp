"""Service for automatic prompt generation for template fields."""
import sys
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime

# Add tools to path
tools_path = Path(__file__).parent.parent.parent.parent.parent / "tools" / "src"
sys.path.insert(0, str(tools_path))

from tools.openai.responses.client import ResponsesClient
from tools.languageDetection.detector import LanguageDetector


class PromptGeneratorService:
    """Service for generating field prompts automatically using LLM."""

    def __init__(self):
        self.client = ResponsesClient()
        self.language_detector = LanguageDetector()

        # Multi-language meta-prompt templates
        self.meta_prompt_templates = {
            'en': """You are an expert prompt engineer specializing in document generation systems. Your task is to generate field-specific prompts for an automated document/presentation generation system.

**Context:**
- Document Type: {document_type}
- Total Fields: {field_count}
- Document Purpose: {document_purpose}

**All Fields:**
{fields_description}

**Critical Requirements:**

1. **Sequential Context Awareness:**
   - Fields will be generated in the order listed above
   - Later prompts should reference earlier fields when relevant
   - Use {{field_name}} syntax to reference previously generated fields
   - Example: "Based on the title '{{presentation_title}}', generate..."

2. **Direct Content Generation:**
   - Each prompt MUST instruct the AI to generate final, insertion-ready content
   - NEVER allow the AI to ask questions, express uncertainty, or request clarification
   - FORBID phrases like "I would need more information" or "Could you clarify"
   - The AI must work with available information and make reasonable assumptions

3. **Style Consistency:**
   - All prompts should enforce a consistent professional tone
   - Specify format, length, and structure requirements
   - Ensure coherence across the entire document

4. **Field-Specific Instructions:**
   - Each prompt should be tailored to its field's purpose
   - Include the field's description and example if provided
   - Specify exact output format (plain text, bullet points, etc.)

**Your Task:**
Generate a JSON object where each key is a field name and each value is a detailed prompt string. The prompts should build upon each other to create a coherent, professional document.

**Output Format (STRICTLY FOLLOW):**
Return ONLY a valid JSON object with this exact structure:
{{
  "field_name_1": "prompt text for field 1...",
  "field_name_2": "prompt text for field 2 that references {{field_name_1}}...",
  "field_name_3": "prompt text for field 3..."
}}

Do not include any markdown, code blocks, explanations, or additional text. Only the pure JSON object.
""",
            'es': """Eres un ingeniero de prompts experto especializado en sistemas de generación de documentos. Tu tarea es generar prompts específicos para cada campo de un sistema automatizado de generación de documentos/presentaciones.

**Contexto:**
- Tipo de Documento: {document_type}
- Total de Campos: {field_count}
- Propósito del Documento: {document_purpose}

**Todos los Campos:**
{fields_description}

**Requisitos Críticos:**

1. **Conciencia de Contexto Secuencial:**
   - Los campos se generarán en el orden listado arriba
   - Los prompts posteriores deben referenciar campos anteriores cuando sea relevante
   - Usa la sintaxis {{nombre_campo}} para referenciar campos previamente generados
   - Ejemplo: "Basándote en el título '{{titulo_presentacion}}', genera..."

2. **Generación Directa de Contenido:**
   - Cada prompt DEBE instruir a la IA a generar contenido final listo para insertar
   - NUNCA permitir que la IA haga preguntas, exprese incertidumbre o solicite aclaraciones
   - PROHIBIR frases como "Necesitaría más información" o "¿Podrías aclarar?"
   - La IA debe trabajar con la información disponible y hacer suposiciones razonables

3. **Consistencia de Estilo:**
   - Todos los prompts deben imponer un tono profesional consistente
   - Especificar formato, longitud y requisitos de estructura
   - Asegurar coherencia en todo el documento

4. **Instrucciones Específicas por Campo:**
   - Cada prompt debe estar adaptado al propósito de su campo
   - Incluir la descripción y ejemplo del campo si se proporcionan
   - Especificar formato de salida exacto (texto plano, etc.)

**Tu Tarea:**
Genera un objeto JSON donde cada clave es el nombre de un campo y cada valor es un string de prompt detallado. Los prompts deben construirse unos sobre otros para crear un documento coherente y profesional.

**Formato de Salida (SEGUIR ESTRICTAMENTE):**
Devuelve SOLO un objeto JSON válido con esta estructura exacta:
{{
  "nombre_campo_1": "texto del prompt para campo 1...",
  "nombre_campo_2": "texto del prompt para campo 2 que referencia {{nombre_campo_1}}...",
  "nombre_campo_3": "texto del prompt para campo 3..."
}}

No incluyas markdown, bloques de código, explicaciones ni texto adicional. Solo el objeto JSON puro.
""",
            'de': """Du bist ein Experte für Prompt-Engineering, spezialisiert auf Dokumentengenerierungssysteme. Deine Aufgabe ist es, feldspezifische Prompts für ein automatisiertes Dokument-/Präsentationsgenerierungssystem zu erstellen.

**Kontext:**
- Dokumenttyp: {document_type}
- Gesamtfelder: {field_count}
- Dokumentzweck: {document_purpose}

**Alle Felder:**
{fields_description}

**Kritische Anforderungen:**

1. **Sequenzielles Kontextbewusstsein:**
   - Felder werden in der oben aufgeführten Reihenfolge generiert
   - Spätere Prompts sollten frühere Felder referenzieren, wenn relevant
   - Verwende die Syntax {{feldname}} um zuvor generierte Felder zu referenzieren
   - Beispiel: "Basierend auf dem Titel '{{präsentationstitel}}', generiere..."

2. **Direkte Inhaltsgenerierung:**
   - Jeder Prompt MUSS die KI anweisen, fertigen, einfügbaren Inhalt zu generieren
   - NIEMALS der KI erlauben, Fragen zu stellen, Unsicherheit auszudrücken oder Klärung zu verlangen
   - VERBIETE Phrasen wie "Ich bräuchte mehr Informationen" oder "Könntest du klären"
   - Die KI muss mit verfügbaren Informationen arbeiten und vernünftige Annahmen treffen

3. **Stilkonsistenz:**
   - Alle Prompts sollten einen konsistenten professionellen Ton durchsetzen
   - Format, Länge und Strukturanforderungen spezifizieren
   - Kohärenz über das gesamte Dokument sicherstellen

4. **Feldspezifische Anweisungen:**
   - Jeder Prompt sollte auf den Zweck seines Feldes zugeschnitten sein
   - Beschreibung und Beispiel des Feldes einbeziehen, falls vorhanden
   - Exaktes Ausgabeformat spezifizieren (Klartext, Aufzählungen, etc.)

**Deine Aufgabe:**
Generiere ein JSON-Objekt, bei dem jeder Schlüssel ein Feldname und jeder Wert ein detaillierter Prompt-String ist. Die Prompts sollten aufeinander aufbauen, um ein kohärentes, professionelles Dokument zu erstellen.

**Ausgabeformat (STRIKT BEFOLGEN):**
Gib NUR ein gültiges JSON-Objekt mit dieser exakten Struktur zurück:
{{
  "feldname_1": "Prompt-Text für Feld 1...",
  "feldname_2": "Prompt-Text für Feld 2, der {{feldname_1}} referenziert...",
  "feldname_3": "Prompt-Text für Feld 3..."
}}

Füge kein Markdown, keine Code-Blöcke, Erklärungen oder zusätzlichen Text hinzu. Nur das reine JSON-Objekt.
""",
            'fr': """Vous êtes un expert en ingénierie de prompts spécialisé dans les systèmes de génération de documents. Votre tâche consiste à générer des prompts spécifiques pour un système automatisé de génération de documents/présentations.

**Contexte:**
- Type de Document: {document_type}
- Nombre Total de Champs: {field_count}
- Objectif du Document: {document_purpose}

**Tous les Champs:**
{fields_description}

**Exigences Critiques:**

1. **Conscience du Contexte Séquentiel:**
   - Les champs seront générés dans l'ordre listé ci-dessus
   - Les prompts ultérieurs doivent référencer les champs antérieurs lorsque pertinent
   - Utilisez la syntaxe {{nom_champ}} pour référencer les champs générés précédemment
   - Exemple: "En vous basant sur le titre '{{titre_presentation}}', générez..."

2. **Génération Directe de Contenu:**
   - Chaque prompt DOIT instruire l'IA à générer un contenu final prêt à l'insertion
   - Ne JAMAIS permettre à l'IA de poser des questions, exprimer de l'incertitude ou demander des clarifications
   - INTERDIRE les phrases comme "J'aurais besoin de plus d'informations" ou "Pourriez-vous clarifier"
   - L'IA doit travailler avec les informations disponibles et faire des hypothèses raisonnables

3. **Cohérence de Style:**
   - Tous les prompts doivent imposer un ton professionnel cohérent
   - Spécifier le format, la longueur et les exigences de structure
   - Assurer la cohérence dans tout le document

4. **Instructions Spécifiques aux Champs:**
   - Chaque prompt doit être adapté à l'objectif de son champ
   - Inclure la description et l'exemple du champ s'ils sont fournis
   - Spécifier le format de sortie exact (texte brut, puces, etc.)

**Votre Tâche:**
Générez un objet JSON où chaque clé est un nom de champ et chaque valeur est une chaîne de prompt détaillée. Les prompts doivent se construire les uns sur les autres pour créer un document cohérent et professionnel.

**Format de Sortie (SUIVRE STRICTEMENT):**
Retournez UNIQUEMENT un objet JSON valide avec cette structure exacte:
{{
  "nom_champ_1": "texte du prompt pour champ 1...",
  "nom_champ_2": "texte du prompt pour champ 2 qui référence {{nom_champ_1}}...",
  "nom_champ_3": "texte du prompt pour champ 3..."
}}

N'incluez pas de markdown, de blocs de code, d'explications ou de texte supplémentaire. Uniquement l'objet JSON pur.
""",
            'it': """Sei un esperto di prompt engineering specializzato in sistemi di generazione di documenti. Il tuo compito è generare prompt specifici per un sistema automatizzato di generazione di documenti/presentazioni.

**Contesto:**
- Tipo di Documento: {document_type}
- Campi Totali: {field_count}
- Scopo del Documento: {document_purpose}

**Tutti i Campi:**
{fields_description}

**Requisiti Critici:**

1. **Consapevolezza del Contesto Sequenziale:**
   - I campi saranno generati nell'ordine elencato sopra
   - I prompt successivi dovrebbero riferirsi ai campi precedenti quando rilevante
   - Usa la sintassi {{nome_campo}} per riferirsi ai campi generati in precedenza
   - Esempio: "Basandoti sul titolo '{{titolo_presentazione}}', genera..."

2. **Generazione Diretta del Contenuto:**
   - Ogni prompt DEVE istruire l'IA a generare contenuto finale pronto per l'inserimento
   - MAI permettere all'IA di fare domande, esprimere incertezza o richiedere chiarimenti
   - VIETA frasi come "Avrei bisogno di più informazioni" o "Potresti chiarire"
   - L'IA deve lavorare con le informazioni disponibili e fare ipotesi ragionevoli

3. **Coerenza di Stile:**
   - Tutti i prompt devono imporre un tono professionale coerente
   - Specificare formato, lunghezza e requisiti di struttura
   - Garantire coerenza in tutto il documento

4. **Istruzioni Specifiche per Campo:**
   - Ogni prompt deve essere adattato allo scopo del suo campo
   - Includere la descrizione e l'esempio del campo se forniti
   - Specificare il formato di output esatto (testo semplice, elenchi puntati, etc.)

**Il Tuo Compito:**
Genera un oggetto JSON dove ogni chiave è un nome di campo e ogni valore è una stringa di prompt dettagliata. I prompt dovrebbero costruirsi l'uno sull'altro per creare un documento coerente e professionale.

**Formato di Output (SEGUIRE RIGOROSAMENTE):**
Restituisci SOLO un oggetto JSON valido con questa struttura esatta:
{{
  "nome_campo_1": "testo del prompt per campo 1...",
  "nome_campo_2": "testo del prompt per campo 2 che riferisce {{nome_campo_1}}...",
  "nome_campo_3": "testo del prompt per campo 3..."
}}

Non includere markdown, blocchi di codice, spiegazioni o testo aggiuntivo. Solo l'oggetto JSON puro.
"""
        }

    def _detect_language(self, fields: List[Dict]) -> str:
        """
        Detect language from field descriptions and examples.

        Args:
            fields: List of field dictionaries with description and example

        Returns:
            ISO 639-1 language code ('en', 'es', 'de', 'fr', 'it')
            Defaults to 'en' on error or unsupported language
        """
        # Collect text from fields
        text_samples = []
        for field in fields:
            if field.get('description'):
                text_samples.append(field['description'])
            if field.get('example'):
                text_samples.append(field['example'])

        combined_text = ' '.join(text_samples)

        if not combined_text.strip():
            return 'en'

        try:
            detected = self.language_detector._detect_language_from_text(combined_text)
            if detected in ['en', 'es', 'de', 'fr', 'it']:
                return detected
            else:
                return 'en'
        except (ValueError, ImportError, Exception):
            return 'en'

    def _infer_document_type(self, fields: List[Dict], doc_type: str) -> str:
        """
        Infer the document type and purpose from fields.

        Args:
            fields: List of field dictionaries
            doc_type: File type ('pptx' or 'docx')

        Returns:
            Human-readable document type description
        """
        field_names = [f.get('name', '').lower() for f in fields]

        # Check for common patterns
        if any('pestel' in name or 'political' in name or 'economic' in name for name in field_names):
            return "PESTEL Analysis Report" if doc_type == 'docx' else "PESTEL Analysis Presentation"
        elif any('porter' in name or 'competitive' in name or 'rivalry' in name for name in field_names):
            return "Porter's Five Forces Analysis" if doc_type == 'docx' else "Competitive Analysis Presentation"
        elif any('swot' in name for name in field_names):
            return "SWOT Analysis"
        elif any('strategy' in name or 'strategic' in name for name in field_names):
            return "Strategic Report" if doc_type == 'docx' else "Strategy Presentation"
        elif any('market' in name for name in field_names):
            return "Market Analysis Report" if doc_type == 'docx' else "Market Analysis Presentation"
        elif any('financial' in name or 'revenue' in name for name in field_names):
            return "Financial Report" if doc_type == 'docx' else "Financial Presentation"
        else:
            return "Professional Report" if doc_type == 'docx' else "Business Presentation"

    def _format_fields_description(self, fields: List[Dict]) -> str:
        """
        Format field descriptions for the meta-prompt.

        Args:
            fields: List of field dictionaries

        Returns:
            Formatted string describing all fields
        """
        descriptions = []
        for i, field in enumerate(fields, 1):
            name = field.get('name', field.get('template', 'unknown'))
            desc = field.get('description', 'No description')
            example = field.get('example', 'No example')

            descriptions.append(
                f"{i}. Field: '{name}'\n"
                f"   Description: {desc}\n"
                f"   Example: {example}"
            )

        return "\n\n".join(descriptions)

    def _parse_llm_response(self, response: str) -> Dict[str, str]:
        """
        Parse LLM response into field prompts dictionary.

        Args:
            response: LLM response string (should be JSON)

        Returns:
            Dictionary mapping field names to prompt strings

        Raises:
            ValueError: If response is not valid JSON
        """
        # Try to extract JSON from response (handle markdown code blocks)
        response = response.strip()

        # Remove markdown code blocks if present
        if response.startswith('```'):
            lines = response.split('\n')
            # Remove first line (```json or ```)
            lines = lines[1:]
            # Remove last line (```)
            if lines and lines[-1].strip() == '```':
                lines = lines[:-1]
            response = '\n'.join(lines)

        try:
            prompts = json.loads(response)
            if not isinstance(prompts, dict):
                raise ValueError("Response is not a JSON object")
            return prompts
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse LLM response as JSON: {str(e)}")

    async def generate_prompts(
        self,
        fields: List[Dict],
        document_type: str = "pptx"
    ) -> Dict[str, Dict]:
        """
        Generate prompts for all fields in a template.

        Args:
            fields: List of field dictionaries with name, description, example
            document_type: Type of document ('pptx' or 'docx')

        Returns:
            Dictionary mapping field names to FieldPromptData-compatible dicts
            Format: {field_name: {prompt: str, file_scope: str, selected_files: list}}

        Raises:
            Exception: If prompt generation fails
        """
        if not fields:
            raise ValueError("No fields provided for prompt generation")

        # Detect language
        language = self._detect_language(fields)

        # Infer document purpose
        doc_purpose = self._infer_document_type(fields, document_type)

        # Get appropriate meta-prompt template
        template = self.meta_prompt_templates.get(language, self.meta_prompt_templates['en'])

        # Format fields description
        fields_desc = self._format_fields_description(fields)

        # Build meta-prompt
        meta_prompt = template.format(
            document_type=doc_purpose,
            field_count=len(fields),
            document_purpose=doc_purpose,
            fields_description=fields_desc
        )

        # Generate prompts using LLM
        try:
            response = await self.client.agenerate(
                input=meta_prompt,
                reasoning_effort="high"
            )

            # Parse response
            field_prompts = self._parse_llm_response(response)

            # Convert to FieldPromptData format
            result = {}
            for field in fields:
                field_name = field.get('name', field.get('template', ''))
                if field_name in field_prompts:
                    result[field_name] = {
                        "prompt": field_prompts[field_name],
                        "file_scope": "global",  # Default to global
                        "selected_files": []
                    }
                else:
                    # Fallback: create a basic prompt if LLM didn't generate one
                    desc = field.get('description', '')
                    example = field.get('example', '')
                    fallback_prompt = f"Generate content for the field '{field_name}'."
                    if desc:
                        fallback_prompt += f" Description: {desc}."
                    if example:
                        fallback_prompt += f" Example: {example}."
                    fallback_prompt += " Provide final, insertion-ready content without asking questions."

                    result[field_name] = {
                        "prompt": fallback_prompt,
                        "file_scope": "global",
                        "selected_files": []
                    }

            return result

        except Exception as e:
            raise Exception(f"Failed to generate prompts: {str(e)}")
