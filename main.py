import discord
from groq import Groq
import os
from dotenv import load_dotenv

# Carrega as chaves secretas (.env precisa ter DISCORD_TOKEN e GROQ_API_KEY)
load_dotenv()

# Configuração da Groq
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Configuração do Discord
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'Bot online e pronto! Conectado como {client.user}')

@client.event
async def on_message(message):
    # Ignora mensagens do próprio bot
    if message.author == client.user:
        return

    # Gatilho para o bot responder
    if message.content.startswith('!ia '):
        pergunta = message.content[4:] 
        
        async with message.channel.typing():
            try:
                # Fazendo o pedido para a Groq
                chat_completion = groq_client.chat.completions.create(
                    messages=[
                        {
                            "role": "user",
                            "content": pergunta,
                        }
                    ],
                    model="llama-3.1-8b-instant", # Modelo atualizado
                )
                
                # Extraindo apenas o texto da resposta
                resposta_ia = chat_completion.choices[0].message.content
                
                # O Discord tem um limite de 2000 caracteres por mensagem.
                # Se a resposta for maior, a API do Discord recusa. 
                # Cortando aqui preventivamente:
                if len(resposta_ia) > 2000:
                    resposta_ia = resposta_ia[:1996] + "..."
                    
                await message.channel.send(resposta_ia)
                
            except Exception as e:
                await message.channel.send(f"Erro na comunicação com a Groq: {e}")

# Inicia o bot
client.run(os.getenv("DISCORD_TOKEN"))