import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from dotenv import load_dotenv

load_dotenv()
api_key=os.getenv("GROQ_API_KEY")

# Initialize Groq
llm = ChatGroq(
    temperature=0, 
    model_name="openai/gpt-oss-20b",
    api_key=api_key
)

def analyze_quotes_with_llm(item_name, quotes, budget_limit):
    parser = JsonOutputParser()
    prompt = ChatPromptTemplate.from_template(
        """
        You are an expert Office Manager AI.
        Your goal is to buy '{item_name}' within a budget of ${budget_limit}.
        
        Here are the vendor quotes available:
        {quotes}
        
        RULES:
        1. If a price is strictly above the budget (${budget_limit}), ignore it.
        2. Prefer vendors with higher reputation scores (0-100) unless the price difference is massive (>20%).
        3. If no quote is suitable, return null.
        
        Return your decision in this VALID JSON format:
        {{
            "selected_vendor_id": <int or null>,
            "reasoning": "<brief explanation of why you picked this>"
        }}
        """
    )
    chain = prompt | llm | parser
    try:
        return chain.invoke({
            "item_name": item_name,
            "quotes": quotes,
            "budget_limit": budget_limit
        })
    except Exception as e:
        return {"selected_vendor_id": None, "reasoning": f"LLM Error: {e}"}

def draft_dispute_email(vendor_name, error_msg, amount):
    prompt = ChatPromptTemplate.from_template(
        """
        Write a short, professional, and firm email to vendor '{vendor_name}'.
        Subject: Payment Dispute - Transaction Failed
        
        Context:
        We tried to pay ${amount} USDC for an office supply order, but the transaction failed.
        Error received from Payment Gateway: {error_msg}
        
        Action:
        Tell them we have recorded this failure and will temporarily pause future orders until this is resolved.
        Sign it as 'OfficeOps AI Agent'.
        """
    )
    chain = prompt | llm
    return chain.invoke({
        "vendor_name": vendor_name, 
        "error_msg": error_msg,
        "amount": amount
    }).content