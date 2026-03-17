import discord
from discord.ext import commands

TOKEN = "SEU_TOKEN_AQUI"

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

players = {}

# ---------------- CRIAR JOGADOR ---------------- #

def criar_jogador(user_id, nome):

    players[user_id] = {
        "nome": nome,
        "xp": 10,
        "forca": 0,
        "agilidade": 0,
        "percepcao": 0,
        "inteligencia": 0,
        "vontade": 0,
        "adaptacao": 0
    }

# ---------------- EMBED DA FICHA ---------------- #

def criar_embed(player):

    embed = discord.Embed(
        title=f"Ficha de {player['nome']}",
        color=0x00ff00
    )

    embed.add_field(name="XP", value=player["xp"], inline=False)

    embed.add_field(name="💪 Força", value=player["forca"])
    embed.add_field(name="🏃 Agilidade", value=player["agilidade"])
    embed.add_field(name="👁 Percepção", value=player["percepcao"])
    embed.add_field(name="🧠 Inteligência", value=player["inteligencia"])
    embed.add_field(name="🔥 Vontade", value=player["vontade"])
    embed.add_field(name="🔧 Adaptação", value=player["adaptacao"])

    return embed

# ---------------- BOTÕES ---------------- #

class FichaView(discord.ui.View):

    def __init__(self, user_id):
        super().__init__(timeout=None)
        self.user_id = user_id

    async def upgrade(self, interaction, atributo):

        if interaction.user.id != self.user_id:
            await interaction.response.send_message(
                "Você não pode mexer na ficha de outro jogador.",
                ephemeral=True
            )
            return

        player = players[self.user_id]

        xp = player["xp"]
        nivel = player[atributo]

        custo = nivel + 1

        if xp >= custo:

            player["xp"] -= custo
            player[atributo] += 1

            embed = criar_embed(player)

            await interaction.response.edit_message(
                embed=embed,
                view=FichaView(self.user_id)
            )

        else:

            await interaction.response.send_message(
                "XP insuficiente.",
                ephemeral=True
            )

# ---------------- BOTÕES DOS ATRIBUTOS ---------------- #

    @discord.ui.button(label="💪 Força", style=discord.ButtonStyle.red)
    async def forca(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.upgrade(interaction, "forca")

    @discord.ui.button(label="🏃 Agilidade", style=discord.ButtonStyle.green)
    async def agilidade(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.upgrade(interaction, "agilidade")

    @discord.ui.button(label="👁 Percepção", style=discord.ButtonStyle.blurple)
    async def percepcao(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.upgrade(interaction, "percepcao")

    @discord.ui.button(label="🧠 Inteligência", style=discord.ButtonStyle.gray)
    async def inteligencia(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.upgrade(interaction, "inteligencia")

    @discord.ui.button(label="🔥 Vontade", style=discord.ButtonStyle.red)
    async def vontade(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.upgrade(interaction, "vontade")

    @discord.ui.button(label="🔧 Adaptação", style=discord.ButtonStyle.green)
    async def adaptacao(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.upgrade(interaction, "adaptacao")

# ---------------- ENVIAR FICHA ---------------- #

async def enviar_ficha(canal, user_id):

    player = players[user_id]

    embed = criar_embed(player)

    view = FichaView(user_id)

    await canal.send(embed=embed, view=view)

# ---------------- QUANDO ENTRAR NO SERVIDOR ---------------- #

@bot.event
async def on_member_join(member):

    if member.bot:
        return

    guild = member.guild

    if member.id not in players:
        criar_jogador(member.id, member.name)

    categoria = discord.utils.get(guild.categories, name="FICHAS")

    if categoria is None:
        categoria = await guild.create_category("FICHAS")

    canal = await guild.create_text_channel(
        name=f"ficha-{member.name}",
        category=categoria
    )

    # ninguém vê
    await canal.set_permissions(guild.default_role, read_messages=False)

    # jogador vê apenas o dele
    await canal.set_permissions(member, read_messages=True, send_messages=False)

    await enviar_ficha(canal, member.id)

# ---------------- COMANDO ADMIN XP ---------------- #

@bot.command()
async def xp(ctx, membro: discord.Member, quantidade: int):

    if not ctx.author.guild_permissions.administrator:
        await ctx.send("❌ Apenas administradores podem alterar XP.")
        return

    if membro.id not in players:
        await ctx.send("Esse jogador não possui ficha.")
        return

    players[membro.id]["xp"] += quantidade

    await ctx.send(f"✅ {membro.name} recebeu {quantidade} XP.")

# ---------------- BOT ONLINE ---------------- #

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")

bot.run("MTQ4MzI1MzQ1NDU0NDU3MjQ4OQ.GhL2sY._aoYy8LtOKslH_4oJM5h2jdGJv_m4uy3IVdOVI")