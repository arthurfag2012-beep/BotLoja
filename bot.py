import discord
from discord.ext import commands

TOKEN = "oculto"

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


# =========================
# PRODUTOS
# =========================

PRODUTOS = {
    # OTIMIZAÇÃO
    "otimizacao_basica": {
        "nome": "Otimização Básica",
        "preco": 10.00
    },
    "otimizacao_avancada": {
        "nome": "Otimização Avançada",
        "preco": 20.00
    },
    "otimizacao_ultra": {
        "nome": "Otimização Ultra",
        "preco": 30.00
    },
    "otimizacao_premium": {
        "nome": "Otimização Premium",
        "preco": 30.00
    },

    # FIVEM
    "fivem_basica": {
        "nome": "FiveM Básica",
        "preco": 10.00
    },
    "fivem_avancada": {
        "nome": "FiveM Avançada",
        "preco": 15.00
    },
    "fivem_ultra": {
        "nome": "FiveM Ultra",
        "preco": 20.00
    },

    # WINDOWS
    "windows_basica": {
        "nome": "Windows Básica",
        "preco": 15.00
    },
    "windows_avancada": {
        "nome": "Windows Avançada",
        "preco": 25.00
    },
    "windows_ultra": {
        "nome": "Windows Ultra",
        "preco": 40.00
    },

    # OUTROS
    "config_fps": {
        "nome": "Configuração FPS",
        "preco": 10.00
    },
    "resolucoes": {
        "nome": "Resoluções",
        "preco": 5.00
    }
}


# =========================
# BOT ONLINE
# =========================

@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")


# =========================
# MENU DE PRODUTOS
# =========================

class ProdutoSelect(discord.ui.Select):

    def __init__(self):

        opcoes = []

        for id_produto, produto in PRODUTOS.items():

            opcoes.append(
                discord.SelectOption(
                    label=produto["nome"],
                    description=f"R$ {produto['preco']:.2f}",
                    value=id_produto
                )
            )

        super().__init__(
            placeholder="🛒 Escolha seu produto...",
            options=opcoes
        )

    async def callback(self, interaction: discord.Interaction):

        produto_id = self.values[0]
        produto = PRODUTOS[produto_id]

        embed = discord.Embed(
            title="🛒 Produto selecionado",
            description=(
                f"**Produto:** {produto['nome']}\n"
                f"**Preço:** R$ {produto['preco']:.2f}\n\n"
                "Clique em **Continuar** para prosseguir."
            ),
            color=discord.Color.blue()
        )

        await interaction.response.send_message(
            embed=embed,
            view=ConfirmarProduto(produto_id),
            ephemeral=True
        )


class ProdutosView(discord.ui.View):

    def __init__(self):

        super().__init__(timeout=None)

        self.add_item(ProdutoSelect())


# =========================
# CONFIRMAR PRODUTO
# =========================

class ConfirmarProduto(discord.ui.View):

    def __init__(self, produto_id):

        super().__init__(timeout=300)

        self.produto_id = produto_id

    @discord.ui.button(
        label="Continuar",
        emoji="➡️",
        style=discord.ButtonStyle.green
    )
    async def continuar(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):

        produto = PRODUTOS[self.produto_id]

        await interaction.response.send_message(
            f"✅ **{produto['nome']}** selecionado!\n"
            f"💰 Valor: **R$ {produto['preco']:.2f}**\n\n"
            "A próxima etapa será o pagamento PIX.",
            ephemeral=True
        )


# =========================
# BOTÃO COMPRAR
# =========================

class ComprarView(discord.ui.View):

    def __init__(self):

        super().__init__(timeout=None)

    @discord.ui.button(
        label="Comprar",
        emoji="🛒",
        style=discord.ButtonStyle.green
    )
    async def comprar(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):

        guild = interaction.guild
        usuario = interaction.user

        nome_canal = f"carrinho-{usuario.id}"

        canal_existente = discord.utils.get(
            guild.text_channels,
            name=nome_canal
        )

        if canal_existente:

            await interaction.response.send_message(
                f"❌ Você já possui um carrinho: {canal_existente.mention}",
                ephemeral=True
            )

            return

        overwrites = {

            guild.default_role: discord.PermissionOverwrite(
                view_channel=False
            ),

            usuario: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True
            ),

            guild.me: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                manage_channels=True
            )
        }

        canal = await guild.create_text_channel(
            nome_canal,
            overwrites=overwrites
        )

        await interaction.response.send_message(
            f"🛒 Carrinho criado: {canal.mention}",
            ephemeral=True
        )

        embed = discord.Embed(
            title="🛒 Seu carrinho",
            description=(
                f"Olá {usuario.mention}!\n\n"
                "Escolha abaixo o produto que deseja comprar."
            ),
            color=discord.Color.blue()
        )

        await canal.send(
            embed=embed,
            view=ProdutosView()
        )


# =========================
# PAINEL
# =========================

@bot.command()
@commands.has_permissions(administrator=True)
async def painel(ctx):

    embed = discord.Embed(
        title="🛒 LOJA",
        description=(
            "Escolha uma das nossas opções de serviço.\n\n"
            "Clique em **Comprar** para abrir seu carrinho."
        ),
        color=discord.Color.blue()
    )

    embed.add_field(
        name="🖥️ Otimização",
        value=(
            "Básica — R$ 10,00\n"
            "Avançada — R$ 20,00\n"
            "Ultra — R$ 30,00\n"
            "Premium — R$ 30,00"
        ),
        inline=False
    )

    embed.add_field(
        name="🎮 Otimização FiveM",
        value=(
            "Básica — R$ 10,00\n"
            "Avançada — R$ 15,00\n"
            "Ultra — R$ 20,00"
        ),
        inline=False
    )

    embed.add_field(
        name="⚙️ Otimização Windows",
        value=(
            "Básica — R$ 15,00\n"
            "Avançada — R$ 25,00\n"
            "Ultra — R$ 40,00"
        ),
        inline=False
    )

    embed.add_field(
        name="🚀 Outros serviços",
        value=(
            "Configuração FPS — R$ 10,00\n"
            "Resoluções — R$ 5,00"
        ),
        inline=False
    )

    await ctx.send(
        embed=embed,
        view=ComprarView()
    )


# =========================
# INICIAR BOT
# =========================

bot.run(TOKEN)