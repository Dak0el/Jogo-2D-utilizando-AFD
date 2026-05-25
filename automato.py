class AutomatoPersonagem:

    def __init__(self, Alfabeto):
        self.alfabeto = str(Alfabeto)
        self.estados = set()
        self.transicoes = dict()
        self.inicial = None
        self.__estadoAtual = None
        self.acoes_dos_estados = dict()

    def inicializa(self):
        self.__estadoAtual = self.inicial

    def criaEstado(self, id, imagens, inicial=False):

        self.estados.add(id)
        self.acoes_dos_estados[id] = imagens  # Associa o estado à imagem
        if inicial:
            self.inicial = id
            self.__estadoAtual = id

    def criaTransicao(self, origem, destino, simbolo):
        self.transicoes[(origem, simbolo)] = destino

    def processar_tecla(self, simbolo):
        # Verifica se existe transição para o estado atual com o símbolo recebido
        transicao = (self.__estadoAtual, simbolo)
        if transicao in self.transicoes:
            self.__estadoAtual = self.transicoes[transicao]
            return True  # Houve mudança
        return False

    def obter_estado_atual(self):
        return self.__estadoAtual

    def forcar_estado(self, id_estado):
        """Útil para forçar o personagem a voltar para a posição 'Parado' após um ataque"""
        self.__estadoAtual = id_estado