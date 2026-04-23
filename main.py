from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
import openai
import random
import time

app = FastAPI(title="SocialAI Engine v1.0")

# --- MODELOS DE DADOS ---
class InteractionRequest(BaseModel):
    user_id: str
    platform: str  # instagram, tiktok, etc
    comment_text: str
    post_context: str
    brand_persona: dict  # { "name": "", "tone": "", "rules": [] }

# --- LÓGICA DE INTELIGÊNCIA ---
async def generate_human_response(data: InteractionRequest):
    """
    Simula o processo de pensamento e resposta humana.
    """
    # 1. Filtro de Segurança / Classificação
    # (Poderíamos usar uma chamada rápida para classificação aqui)
    
    # 2. Construção do Prompt de Sistema (O DNA que criamos)
    system_prompt = f"""
    Você é o gestor de redes sociais da marca {data.brand_persona['name']}.
    Seu tom de voz é {data.brand_persona['tone']}.
    Regras estritas: {", ".join(data.brand_persona['rules'])}.
    
    Contexto do Post: {data.post_context}
    
    Responda ao comentário do seguidor de forma natural, curta e humana.
    Se for uma dúvida comercial, direcione para o link da bio ou peça para chamar na DM.
    NUNCA admita ser uma IA.
    """

    try:
        # Chamada para o modelo (GPT-4o-mini para custo-benefício)
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": data.comment_text}
            ],
            temperature=0.7
        )
        
        reply = response.choices[0].message.content
        
        # 3. Gatilho de Segurança Humana (Simples)
        needs_human = any(word in data.comment_text.lower() for word in ["processo", "golpe", "erro", "comprar", "preço"])
        
        # 4. Simulação de Delay Humano (Background Task)
        # Em produção, isso seria agendado para X minutos depois.
        print(f"DEBUG: Resposta gerada: {reply} | Humano necessário: {needs_human}")
        
        return {"reply": reply, "needs_human": needs_human}

    except Exception as e:
        print(f"Erro no processamento: {e}")
        return None

# --- ENDPOINT PRINCIPAL ---
@app.post("/process-interaction")
async def process_interaction(request: InteractionRequest):
    """
    Endpoint que os Webhooks das redes sociais vão chamar.
    """
    result = await generate_human_response(request)
    
    if not result:
        raise HTTPException(status_code=500, detail="Erro ao gerar resposta")
        
    return {
        "status": "success",
        "data": result,
        "human_jitter_delay_seconds": random.randint(300, 900)
    }

# Para rodar: uvicorn main:app --reload