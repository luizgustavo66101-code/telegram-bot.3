import telebot
from openai import OpenAI
import os

# ========== CONFIGURAÇÃO ==========
# Substitua "SEU_TOKEN_AQUI" pelo seu token do bot do Telegram
TELEGRAM_TOKEN = "SEU_TOKEN_AQUI"

# Inicializar cliente OpenAI (funciona no Replit com variáveis de ambiente)
client = OpenAI()

# Inicializar bot
bot = telebot.TeleBot(TELEGRAM_TOKEN)

# Dicionário para manter histórico de conversas por usuário
chat_history = {}

# ========== FUNÇÕES ==========
def get_ai_response(chat_id, user_message):
    """Envia a mensagem para a IA e retorna a resposta."""
    if chat_id not in chat_history:
        chat_history[chat_id] = [
            {"role": "system", "content": "Você é um assistente pessoal amigável, prestativo e humano. Responda de forma natural e clara em Português Brasileiro."}
        ]
    
    # Adiciona mensagem do usuário ao histórico
    chat_history[chat_id].append({"role": "user", "content": user_message})
    
    # Limita o histórico para não ficar muito longo (últimas 10 mensagens)
    if len(chat_history[chat_id]) > 11:
        chat_history[chat_id] = [chat_history[chat_id][0]] + chat_history[chat_id][-10:]

    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=chat_history[chat_id]
        )
        ai_message = response.choices[0].message.content
        
        # Adiciona resposta da IA ao histórico
        chat_history[chat_id].append({"role": "assistant", "content": ai_message})
        return ai_message
    except Exception as e:
        print(f"Erro na API da IA: {e}")
        return "Desculpe, tive um probleminha para processar isso agora. Pode tentar de novo?"

# ========== HANDLERS DO BOT ==========
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = (
        "Olá! Eu sou seu novo assistente inteligente. 🤖\n\n"
        "Estou integrado ao cérebro do Manus para conversar com você como uma pessoa real.\n"
        "Como posso te ajudar hoje?"
    )
    bot.reply_to(message, welcome_text)

@bot.message_handler(func=lambda message: True)
def echo_all(message):
    # Mostra que o bot está "digitando" para parecer mais humano
    bot.send_chat_action(message.chat.id, 'typing')
    
    response = get_ai_response(message.chat.id, message.text)
    bot.reply_to(message, response)

# ========== INICIAR BOT ==========
if __name__ == "__main__":
    print("Bot iniciado... Aguardando mensagens no Telegram!")
    bot.infinity_polling()
