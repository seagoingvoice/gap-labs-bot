import threading
import os
import json
from datetime import datetime
from flask import Flask, request, jsonify
import discord
from discord import app_commands
from dotenv import load_dotenv

# ==================== CONFIGURACIÓN ====================
load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")

app = Flask(__name__)

leaks = []  # Para logs (puedes cambiar a base de datos después)

# ==================== CLIENTE DISCORD ====================
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

client = discord.Client(intents=intents)

# ==================== COMANDOS SLASH ====================
tree = app_commands.CommandTree(client)

@tree.command(name="gap", description="Recibe y procesa un leak del servidor GAP.LABS")
@app_commands.describe(
    codigo="Código de Sesión",
    servidor="Nombre del servidor",
    vias="Vías",
    limite_velocidad="Límite de Velocidad",
    trabajo_requerido="Trabajo Requerido",
    notas="Notas Adicionales"
)
async def gap_command(interaction: discord.Interaction, codigo: str, servidor: str, vias: str, limite_velocidad: str, trabajo_requerido: str, notas: str):
    await interaction.response.send_message("🔄 **Recibiendo leak...**", ephemeral=False)
    
    embed = discord.Embed(title="📡 Nuevo Leak GAP.LABS", color=0x00ff00, timestamp=datetime.now())
    embed.add_field(name="🔑 Código de Sesión", value=f"```{codigo}```", inline=False)
    embed.add_field(name="🌐 Servidor", value=servidor, inline=True)
    embed.add_field(name="🛣️ Vías", value=vias, inline=True)
    embed.add_field(name="⚡ Límite de Velocidad", value=limite_velocidad, inline=True)
    embed.add_field(name="💼 Trabajo Requerido", value=trabajo_requerido, inline=True)
    embed.add_field(name="📝 Notas Adicionales", value=notas, inline=False)
    embed.set_footer(text=f"Recibido automáticamente • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    await interaction.followup.send(embed=embed, ephemeral=False)
    leaks.append({"timestamp": datetime.now().isoformat(), "raw": {"codigo": codigo, "servidor": servidor, "vias": vias, "limite_velocidad": limite_velocidad, "trabajo_requerido": trabajo_requerido, "notas": notas}})

@tree.command(name="leak", description="Recibe y procesa un leak del servidor GAP.LABS")
@app_commands.describe(codigo="Código de Sesión", servidor="Nombre del servidor", vias="Vías", limite_velocidad="Límite de Velocidad", trabajo_requerido="Trabajo Requerido", notas="Notas Adicionales")
async def leak_command(interaction: discord.Interaction, codigo: str, servidor: str, vias: str, limite_velocidad: str, trabajo_requerido: str, notas: str):
    await interaction.response.send_message("🔄 **Recibiendo leak...**", ephemeral=False)
    
    embed = discord.Embed(title="📡 Nuevo Leak GAP.LABS", color=0x00ff00, timestamp=datetime.now())
    embed.add_field(name="🔑 Código de Sesión", value=f"```{codigo}```", inline=False)
    embed.add_field(name="🌐 Servidor", value=servidor, inline=True)
    embed.add_field(name="🛣️ Vías", value=vias, inline=True)
    embed.add_field(name="⚡ Límite de Velocidad", value=limite_velocidad, inline=True)
    embed.add_field(name="💼 Trabajo Requerido", value=trabajo_requerido, inline=True)
    embed.add_field(name="📝 Notas Adicionales", value=notas, inline=False)
    embed.set_footer(text=f"Recibido automáticamente • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    await interaction.followup.send(embed=embed, ephemeral=False)
    leaks.append({"timestamp": datetime.now().isoformat(), "raw": {"codigo": codigo, "servidor": servidor, "vias": vias, "limite_velocidad": limite_velocidad, "trabajo_requerido": trabajo_requerido, "notas": notas}})

# ==================== ENDPOINT PARA LA APP GAP.LABS BOT ====================
@app.route("/leak", methods=["POST"])
def leak_endpoint():
    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"status": "error", "message": "No se recibió JSON"}), 400

        leaks.append({"timestamp": datetime.now().isoformat(), "raw": data, "ip": request.remote_addr})
        return jsonify({"status": "success", "message": "Leak procesado correctamente"}), 200

    except Exception as e:
        leaks.append({"timestamp": datetime.now().isoformat(), "error": str(e), "ip": request.remote_addr})
        return jsonify({"status": "error", "message": str(e)}), 500

# ==================== LOGS ====================
@app.route("/logs", methods=["GET"])
def get_logs():
    return jsonify({"total_leaks": len(leaks), "last_5": leaks[-5:] if leaks else []})

@app.route("/")
def home():
    return "Bot Gap Labs activo - Usa /gap o /leak en Discord"

# ==================== INICIO ====================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
@client.event
async def on_ready():
    await tree.sync()
    print(f"Bot conectado como {client.user}")


def iniciar_bot():
    if DISCORD_TOKEN:
        client.run(DISCORD_TOKEN)
    else:
        print("Error: DISCORD_TOKEN no encontrado")


threading.Thread(target=iniciar_bot, daemon=True).start()
