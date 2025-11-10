import csv
from io import StringIO

# Variáveis e Constantes
VALORES_BASE = {
    '1': ('Apartamento', 700.00),
    '2': ('Casa', 900.00),
    '3': ('Estudio', 1200.00)
}

ADICIONAIS = {
    'Apartamento_2Q': 200.00,
    'Casa_2Q': 250.00,
    'Garagem_Apto_Casa': 300.00,
    'Estudio_2_Vagas': 250.00,
    'Estudio_Vaga_Adicional': 60.00,
    'Contrato_Total': 2000.00
}

DESCONTO_APTO_SEM_CRIANCA = 0.05  # 5%


class OrcamentoImovel:
    """
    Classe responsável por calcular o orçamento de aluguel mensal,
    seguindo todas as regras da Imobiliária R.M, e gerar o CSV.
    """

    def __init__(self, tipo_imovel, num_quartos, tem_vaga, vagas_adicionais, tem_criancas, parcelas_contrato):
        self.tipo_imovel = tipo_imovel
        self.num_quartos = num_quartos
        self.tem_vaga = tem_vaga
        self.vagas_adicionais = vagas_adicionais
        self.tem_criancas = tem_criancas
        self.parcelas_contrato = parcelas_contrato
        self.aluguel_mensal = 0.0
        self.detalhes = []

    def calcular_aluguel(self):
        """
        Executa a lógica de cálculo base, adicionais e descontos.
        """
        # 1. Definição do Aluguel Base
        if self.tipo_imovel == 'Apartamento':
            self.aluguel_mensal = VALORES_BASE['1'][1]
        elif self.tipo_imovel == 'Casa':
            self.aluguel_mensal = VALORES_BASE['2'][1]
        elif self.tipo_imovel == 'Estudio':
            self.aluguel_mensal = VALORES_BASE['3'][1]

        self.detalhes.append(f"Aluguel Base ({self.tipo_imovel} - 1 Quarto/Padrão): R$ {self.aluguel_mensal:,.2f}")

        # 2. Adicionais de Quartos (c, d)
        if self.tipo_imovel != 'Estudio' and self.num_quartos == 2:
            adicional_quartos = 0
            if self.tipo_imovel == 'Apartamento':
                adicional_quartos = ADICIONAIS['Apartamento_2Q']
            elif self.tipo_imovel == 'Casa':
                adicional_quartos = ADICIONAIS['Casa_2Q']

            self.aluguel_mensal += adicional_quartos
            self.detalhes.append(f"+ Adicional 2º Quarto: R$ {adicional_quartos:,.2f}")

        # 3. Adicionais de Garagem/Estacionamento (e, f)
        if self.tem_vaga:
            if self.tipo_imovel in ['Apartamento', 'Casa']:
                adicional_garagem = ADICIONAIS['Garagem_Apto_Casa']
                self.aluguel_mensal += adicional_garagem
                self.detalhes.append(f"+ Vaga de Garagem: R$ {adicional_garagem:,.2f}")

            elif self.tipo_imovel == 'Estudio':
                # 2 Vagas padrão
                adicional_estacionamento = ADICIONAIS['Estudio_2_Vagas']
                self.aluguel_mensal += adicional_estacionamento
                self.detalhes.append(f"+ Estacionamento (2 Vagas): R$ {adicional_estacionamento:,.2f}")

                # Vagas Adicionais
                if self.vagas_adicionais > 0:
                    extra_parking_addon = self.vagas_adicionais * ADICIONAIS['Estudio_Vaga_Adicional']
                    self.aluguel_mensal += extra_parking_addon
                    self.detalhes.append(
                        f"+ {self.vagas_adicionais} Vaga(s) Extra (+R$60/cada): R$ {extra_parking_addon:,.2f}")

        # 4. Desconto para Apartamento sem crianças (g)
        if self.tipo_imovel == 'Apartamento' and not self.tem_criancas:
            desconto = self.aluguel_mensal * DESCONTO_APTO_SEM_CRIANCA
            self.aluguel_mensal -= desconto
            self.detalhes.append(f"- Desconto de 5% (Sem Crianças): R$ {desconto:,.2f}")

        # 5. Cálculo da Parcela do Contrato (b)
        valor_contrato = ADICIONAIS['Contrato_Total']
        parcela_contrato = valor_contrato / self.parcelas_contrato

        # 6. Cálculo do Total Mensal (Primeiras Parcelas)
        total_primeiro_mes = self.aluguel_mensal + parcela_contrato

        return self.aluguel_mensal, parcela_contrato, total_primeiro_mes

    def gerar_csv(self):
        """
        Gera o conteúdo do CSV com 12 parcelas do orçamento.
        """
        aluguel_mensal, parcela_contrato, _ = self.calcular_aluguel()

        # Usa StringIO para criar o conteúdo do arquivo na memória
        output = StringIO()
        writer = csv.writer(output, delimiter=';')

        # Cabeçalho
        writer.writerow(["Mês", "Aluguel", "Parcela Contrato", "Total Mensal"])

        for i in range(1, 13):
            # O contrato é pago apenas nas 'parcelas_contrato' primeiras vezes
            valor_contrato_mes = parcela_contrato if i <= self.parcelas_contrato else 0.00
            total_mes = aluguel_mensal + valor_contrato_mes

            # Converte valores para strings com vírgula como separador decimal para o padrão BR
            row = [
                i,
                f"R$ {aluguel_mensal:,.2f}".replace(',', '_TEMP_').replace('.', ',').replace('_TEMP_', '.'),
                f"R$ {valor_contrato_mes:,.2f}".replace(',', '_TEMP_').replace('.', ',').replace('_TEMP_', '.'),
                f"R$ {total_mes:,.2f}".replace(',', '_TEMP_').replace('.', ',').replace('_TEMP_', '.')
            ]
            writer.writerow(row)

        return output.getvalue()


def main():
    """
    Função principal que gerencia a interação com o usuário via console.
    """
    print("===================================================================")
    print("                GERADOR DE ORÇAMENTO R.M IMOBILIÁRIA               ")
    print("===================================================================")

    # --- 1. Seleção do Tipo de Imóvel ---
    while True:
        print("\nTipos de Locação:")
        for key, (name, value) in VALORES_BASE.items():
            print(f"  {key} - {name} (R$ {value:,.2f} / 1 Quarto)")

        choice = input("Selecione o tipo de imóvel (1, 2 ou 3): ").strip()
        if choice in VALORES_BASE:
            tipo_imovel = VALORES_BASE[choice][0]
            break
        print("Opção inválida. Tente novamente.")

    # --- 2. Número de Quartos (Apenas Casa/Apartamento) ---
    num_quartos = 1
    if tipo_imovel != 'Estudio':
        while True:
            q_input = input("Número de quartos (1 ou 2)? [Padrão: 1]: ").strip() or '1'
            if q_input in ['1', '2']:
                num_quartos = int(q_input)
                break
            print("Opção inválida. Digite 1 ou 2.")

    # --- 3. Vaga de Garagem/Estacionamento ---
    tem_vaga = input("Incluir vaga de Garagem/Estacionamento? (s/n): ").strip().lower() == 's'

    vagas_adicionais = 0
    if tipo_imovel == 'Estudio' and tem_vaga:
        # Se for Estúdio e escolheu vaga, já inclui 2 vagas. Pergunta sobre adicionais.
        while True:
            try:
                ad_vagas = input("Quantas VAGAS ADICIONAIS (além das 2 padrão)? [Padrão: 0]: ").strip() or '0'
                vagas_adicionais = int(ad_vagas)
                if vagas_adicionais >= 0:
                    break
                print("O número de vagas adicionais deve ser 0 ou mais.")
            except ValueError:
                print("Entrada inválida. Digite um número.")

    # --- 4. Possui Crianças (Apenas Apartamento) ---
    tem_criancas = False
    if tipo_imovel == 'Apartamento':
        tem_criancas = input("A família possui crianças? (s/n - Afeta desconto): ").strip().lower() == 's'

    # --- 5. Parcelamento do Contrato ---
    while True:
        p_input = input("Parcelas do Contrato (1 a 5x, R$ 2.000 total)? [Padrão: 1]: ").strip() or '1'
        try:
            parcelas_contrato = int(p_input)
            if 1 <= parcelas_contrato <= 5:
                break
            print("Número de parcelas inválido. Deve ser entre 1 e 5.")
        except ValueError:
            print("Entrada inválida. Digite um número inteiro.")

    # --- 6. Geração do Orçamento ---
    orcamento = OrcamentoImovel(tipo_imovel, num_quartos, tem_vaga, vagas_adicionais, tem_criancas, parcelas_contrato)

    aluguel, parcela_contrato, total_primeiro_mes = orcamento.calcular_aluguel()

    print("\n===================================================================")
    print("                     RESUMO DO ORÇAMENTO                           ")
    print("===================================================================")
    print(f"Tipo de Imóvel: {tipo_imovel}")
    print(f"Número de Quartos: {'N/A' if tipo_imovel == 'Estudio' else num_quartos}")
    print("\nDETALHES DO CÁLCULO DO ALUGUEL MENSAL:")
    for detalhe in orcamento.detalhes:
        print(f"  - {detalhe}")

    print("\n-------------------------------------------------------------------")
    print(f"ALUGUEL MENSAL FINAL:        R$ {aluguel:,.2f}")
    print(f"PARCELA DO CONTRATO ({orcamento.parcelas_contrato}x): R$ {parcela_contrato:,.2f}")
    print("-------------------------------------------------------------------")
    print(f"TOTAL DO 1º MÊS (Aluguel + Contrato): R$ {total_primeiro_mes:,.2f}")
    print("===================================================================")

    # --- 7. Geração do CSV ---
    csv_content = orcamento.gerar_csv()

    # Simula a escrita do arquivo CSV
    csv_filename = "orcamento_12_parcelas.csv"
    try:
        with open(csv_filename, "w", encoding="utf-8") as f:
            f.write(csv_content)
        print(f"\nArquivo CSV gerado com sucesso!")
        print(f"Conteúdo simulado do '{csv_filename}' (12 parcelas):\n")
        print(csv_content)
    except Exception as e:
        # Se for rodado em um ambiente restrito, o save no disco pode falhar.
        # Apenas mostra o conteúdo.
        print(f"\nERRO ao tentar salvar o arquivo CSV: {e}")
        print("\nConteúdo do CSV que seria gerado:\n")
        print(csv_content)


if __name__ == "__main__":
    main()