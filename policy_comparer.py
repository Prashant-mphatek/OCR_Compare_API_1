#!/usr/bin/env python3
"""
Policy Comparison Module

Uses LLM (Llama 3.2 via Ollama) to compare insurance policy documents
based on user-specified parameters and provide recommendations.
"""

import ollama
import json
from pathlib import Path
from typing import List, Dict, Any, Optional


class PolicyComparer:
    """
    Compare insurance policy documents using LLM analysis
    """

    def __init__(self, model_name: str = "llama3.2:latest"):
        """
        Initialize the policy comparer

        Args:
            model_name: Ollama model to use for comparison
        """
        self.model_name = model_name
        self.ocr_outputs_dir = Path("ocr_outputs")

    def read_document(self, filename: str) -> str:
        """
        Read an OCR document

        Args:
            filename: Name of the OCR file

        Returns:
            Document content as string
        """
        file_path = self.ocr_outputs_dir / filename

        if not file_path.exists():
            raise FileNotFoundError(f"Document not found: {filename}")

        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    def extract_parameters(
        self,
        document_content: str,
        parameters: List[str],
        document_name: str
    ) -> Dict[str, Any]:
        """
        Extract specified parameters from a document using LLM

        Args:
            document_content: Full text of the document
            parameters: List of parameters to extract
            document_name: Name of the document for context

        Returns:
            Dictionary of extracted parameters
        """

        # Create prompt for parameter extraction
        prompt = f"""You are an expert insurance policy analyst. Analyze the following insurance policy document and extract ONLY the specific information requested.

Document: {document_name}

Parameters to extract:
{chr(10).join(f"{i+1}. {param}" for i, param in enumerate(parameters))}

Document content:
{document_content[:15000]}

IMPORTANT INSTRUCTIONS:
1. For each parameter, extract the relevant information from the document
2. If information is not found, write "Not specified in document"
3. Be specific and cite exact values (amounts, percentages, ages, etc.)
4. Keep responses concise but informative
5. Return ONLY a JSON object with parameter names as keys

Return your response as a valid JSON object in this exact format:
{{
    "parameter_name": "extracted value or 'Not specified in document'"
}}

JSON Response:"""

        try:
            # Call Ollama LLM
            response = ollama.chat(
                model=self.model_name,
                messages=[{
                    'role': 'user',
                    'content': prompt
                }],
                options={
                    'temperature': 0.1,  # Low temperature for factual extraction
                    'num_predict': 2000,
                }
            )

            # Parse JSON response
            response_text = response['message']['content'].strip()

            # Try to extract JSON from response
            try:
                # Find JSON in response (might have markdown code blocks)
                if '```json' in response_text:
                    json_start = response_text.find('```json') + 7
                    json_end = response_text.find('```', json_start)
                    response_text = response_text[json_start:json_end].strip()
                elif '```' in response_text:
                    json_start = response_text.find('```') + 3
                    json_end = response_text.find('```', json_start)
                    response_text = response_text[json_start:json_end].strip()

                extracted_data = json.loads(response_text)
                return extracted_data

            except json.JSONDecodeError:
                # If JSON parsing fails, return as text
                print(f"Warning: Could not parse JSON from LLM response for {document_name}")
                return {"raw_response": response_text}

        except Exception as e:
            print(f"Error extracting parameters from {document_name}: {str(e)}")
            return {"error": str(e)}

    def compare_documents(
        self,
        doc1_data: Dict[str, Any],
        doc2_data: Dict[str, Any],
        doc1_name: str,
        doc2_name: str,
        parameters: List[str]
    ) -> Dict[str, Any]:
        """
        Compare two documents based on extracted parameters using LLM

        Args:
            doc1_data: Extracted data from document 1
            doc2_data: Extracted data from document 2
            doc1_name: Name of document 1
            doc2_name: Name of document 2
            parameters: Parameters that were compared

        Returns:
            Comparison result with recommendation and reasoning
        """

        # Create comparison prompt
        prompt = f"""You are an expert insurance advisor. Compare these two insurance policy proposals and determine which one is better for the customer.

DOCUMENT 1: {doc1_name}
{json.dumps(doc1_data, indent=2)}

DOCUMENT 2: {doc2_name}
{json.dumps(doc2_data, indent=2)}

Comparison Parameters:
{chr(10).join(f"- {param}" for param in parameters)}

TASK:
1. Analyze each parameter for both documents
2. Determine which document offers better value overall
3. Provide specific reasoning for your recommendation
4. Consider factors like coverage amount, premium cost, value for money, and comprehensiveness

Return your analysis as a JSON object with this EXACT structure:
{{
    "recommended_document": "document1" or "document2",
    "confidence": "high/medium/low",
    "overall_reasoning": "Brief explanation of why this document is better",
    "detailed_analysis": {{
        "parameter_name": {{
            "document1_value": "value from doc1",
            "document2_value": "value from doc2",
            "winner": "document1/document2/tie",
            "reason": "why this document wins for this parameter"
        }}
    }},
    "key_advantages": ["list", "of", "main", "advantages"],
    "considerations": ["important", "things", "to", "note"]
}}

JSON Response:"""

        try:
            response = ollama.chat(
                model=self.model_name,
                messages=[{
                    'role': 'user',
                    'content': prompt
                }],
                options={
                    'temperature': 0.2,
                    'num_predict': 3000,
                }
            )

            response_text = response['message']['content'].strip()

            # Extract JSON from response
            try:
                if '```json' in response_text:
                    json_start = response_text.find('```json') + 7
                    json_end = response_text.find('```', json_start)
                    response_text = response_text[json_start:json_end].strip()
                elif '```' in response_text:
                    json_start = response_text.find('```') + 3
                    json_end = response_text.find('```', json_start)
                    response_text = response_text[json_start:json_end].strip()

                comparison_result = json.loads(response_text)
                return comparison_result

            except json.JSONDecodeError:
                print("Warning: Could not parse comparison JSON")
                return {
                    "recommended_document": "unknown",
                    "confidence": "low",
                    "overall_reasoning": response_text,
                    "detailed_analysis": {},
                    "key_advantages": [],
                    "considerations": ["Could not parse structured analysis"]
                }

        except Exception as e:
            print(f"Error comparing documents: {str(e)}")
            return {
                "error": str(e),
                "recommended_document": "unknown"
            }

    def compare_policies(
        self,
        document1: str,
        document2: str,
        parameters: List[str]
    ) -> Dict[str, Any]:
        """
        Main method to compare two policy documents

        Args:
            document1: Filename of first OCR document
            document2: Filename of second OCR document
            parameters: List of parameters to compare

        Returns:
            Complete comparison result with recommendation
        """

        print(f"Reading documents...")
        # Read documents
        try:
            doc1_content = self.read_document(document1)
            doc2_content = self.read_document(document2)
        except FileNotFoundError as e:
            return {
                "error": str(e),
                "success": False
            }

        print(f"Extracting parameters from {document1}...")
        # Extract parameters from both documents
        doc1_data = self.extract_parameters(doc1_content, parameters, document1)

        print(f"Extracting parameters from {document2}...")
        doc2_data = self.extract_parameters(doc2_content, parameters, document2)

        print(f"Comparing documents...")
        # Compare documents
        comparison = self.compare_documents(
            doc1_data, doc2_data,
            document1, document2,
            parameters
        )

        # Compile final result
        result = {
            "success": True,
            "document1": {
                "filename": document1,
                "extracted_data": doc1_data
            },
            "document2": {
                "filename": document2,
                "extracted_data": doc2_data
            },
            "comparison": comparison,
            "parameters_analyzed": parameters
        }

        return result

    def get_recommendation_summary(self, comparison_result: Dict[str, Any]) -> str:
        """
        Generate a human-readable summary of the comparison

        Args:
            comparison_result: Result from compare_policies()

        Returns:
            Formatted summary string
        """

        if not comparison_result.get("success"):
            return f"Error: {comparison_result.get('error', 'Unknown error')}"

        comparison = comparison_result.get("comparison", {})
        recommended = comparison.get("recommended_document", "unknown")

        if recommended == "document1":
            recommended_file = comparison_result["document1"]["filename"]
        elif recommended == "document2":
            recommended_file = comparison_result["document2"]["filename"]
        else:
            recommended_file = "Unable to determine"

        summary = f"""
POLICY COMPARISON SUMMARY
{'='*60}

RECOMMENDED POLICY: {recommended_file}
Confidence: {comparison.get('confidence', 'N/A').upper()}

REASONING:
{comparison.get('overall_reasoning', 'N/A')}

KEY ADVANTAGES:
{chr(10).join(f"  • {adv}" for adv in comparison.get('key_advantages', ['N/A']))}

IMPORTANT CONSIDERATIONS:
{chr(10).join(f"  • {cons}" for cons in comparison.get('considerations', ['N/A']))}

{'='*60}
"""
        return summary


def check_llama_availability(model_name: str = "llama3.2:latest") -> bool:
    """
    Check if the specified Llama model is available in Ollama

    Args:
        model_name: Name of the model to check

    Returns:
        True if model is available, False otherwise
    """
    try:
        models = ollama.list()
        available_models = [model['name'] for model in models.get('models', [])]

        # Check if model exists (might be listed as llama3.2:latest or just llama3.2)
        model_base = model_name.split(':')[0]
        for available in available_models:
            if model_base in available:
                return True

        return False

    except Exception as e:
        print(f"Error checking Ollama models: {e}")
        return False


# Example usage
if __name__ == "__main__":
    # Example comparison
    comparer = PolicyComparer(model_name="llama3.2:latest")

    # Check if model is available
    if not check_llama_availability():
        print("Warning: llama3.2:latest not found. Please install it:")
        print("  ollama pull llama3.2")
        exit(1)

    # Example parameters
    parameters = [
        "Premium (monthly cost)",
        "Total coverage amount",
        "Coverage for permanent disability",
        "Coverage for death",
        "Maximum coverage age"
    ]

    # Compare documents
    result = comparer.compare_policies(
        "OCR_Ministral_BrightRock - Forrest Gorczany's Cover Proposal - reference 109967710.txt",
        "OCR_Ministral_BrightRock - Leslie Runolfsdottir's Cover Proposal - reference 123673303.txt",
        parameters
    )

    # Print summary
    print(comparer.get_recommendation_summary(result))

    # Print full result as JSON
    print("\nFull comparison result:")
    print(json.dumps(result, indent=2))
