import json
from datetime import datetime
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
import io
from scripts.preparar_c3 import COLUNAS, ler_oracle, descobrir_origem


class LeituraOracleLocalTest(unittest.TestCase):
    def saida(self, registros=None):
        registros = registros or {}
        return '\n'.join(f'C3_INICIO_{t}\n' + '\n'.join(json.dumps(d) for d in registros.get(t, [])) +
                         f'\nC3_FIM_{t}' for t in COLUNAS)

    def executor(self, registros=None, esquemas=None, contagens=None):
        esquemas = esquemas or {'LUCAS_C2_TEST': COLUNAS}
        self.consultas = []
        def executar(args, **kwargs):
            self.assertEqual(args[-4:], ['-s', '/', 'as', 'sysdba'])
            sql = kwargs['input']
            self.consultas.append(sql)
            for proibido in ('INSERT ', 'UPDATE ', 'DELETE ', 'DROP ', 'CREATE ', 'ALTER USER'):
                self.assertNotIn(proibido, sql.upper())
            if 'prompt C3_INICIO_colunas' in sql:
                linhas = [f'{d}|{t.upper()}|{c.upper()}' for d, tabelas in esquemas.items()
                          for t, campos in tabelas.items() for c in campos]
                saida = 'C3_INICIO_colunas\n' + '\n'.join(linhas) + '\nC3_FIM_colunas'
            elif 'prompt C3_INICIO_contagens' in sql:
                linhas = [f'{d}|{t}|{(contagens or {}).get(d, {}).get(t, 0)}'
                          for d, tabelas in esquemas.items()
                          if all(t in tabelas and set(c)<=set(tabelas[t]) for t,c in COLUNAS.items())
                          for t in COLUNAS]
                saida = 'C3_INICIO_contagens\n' + '\n'.join(linhas) + '\nC3_FIM_contagens'
            else:
                saida = self.saida(registros)
            return SimpleNamespace(returncode=0, stdout=saida)
        return executar

    def test_origem_vazia_e_apenas_leitura(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(ler_oracle(self.executor()), {t: [] for t in COLUNAS})
        self.assertIn('FROM "LUCAS_C2_TEST"."FORNECEDORES"', self.consultas[-1])

    def test_erro_oracle_nao_e_dado(self):
        with self.assertRaises(RuntimeError):
            ler_oracle(lambda *a, **k: SimpleNamespace(returncode=0, stdout='ORA-01017'))

    def test_saida_incompleta_bloqueia_carga(self):
        with self.assertRaises(RuntimeError):
            ler_oracle(lambda *a, **k: SimpleNamespace(returncode=0, stdout=''))

    def test_registro_incompleto_bloqueia_carga(self):
        with self.assertRaises(ValueError), redirect_stdout(io.StringIO()):
            ler_oracle(self.executor({'fornecedores': [{'id_fornecedor': 1}]}))

    def test_labdatabase_com_colunas_diferentes_nao_e_consultada(self):
        esquemas = {'LABDATABASE': {t: ('codigo', 'nome') for t in COLUNAS}, 'LUCAS_C2': COLUNAS}
        with redirect_stdout(io.StringIO()):
            ler_oracle(self.executor(esquemas=esquemas))
        self.assertNotIn('"LABDATABASE".', '\n'.join(self.consultas))
        self.assertIn('FROM "LUCAS_C2"."FORNECEDORES"', self.consultas[-1])

    def test_esquema_com_dados_tem_preferencia_sobre_teste_vazio(self):
        ex = self.executor(esquemas={'LUCAS_C2_TEST': COLUNAS, 'LUCAS_C2': COLUNAS},
                           contagens={'LUCAS_C2': {'fornecedores': 3, 'equipamentos': 4, 'manutencoes': 5}})
        with redirect_stdout(io.StringIO()):
            dono, _ = descobrir_origem(ex, preferido='LUCAS_C2_TEST')
        self.assertEqual(dono, 'LUCAS_C2')

    def test_mais_de_uma_origem_preenchida_exige_selecao(self):
        ex=self.executor(esquemas={'ORIGEM_A': COLUNAS, 'ORIGEM_B': COLUNAS},
                         contagens={d:{'fornecedores':1} for d in ('ORIGEM_A','ORIGEM_B')})
        with self.assertRaisesRegex(RuntimeError, 'Mais de um esquema'):
            descobrir_origem(ex)
        self.assertEqual(len(self.consultas), 2)

    def test_nenhum_esquema_compativel_impede_consulta_de_dados(self):
        ex=self.executor(esquemas={'LABDATABASE':{t:('codigo',) for t in COLUNAS}})
        with self.assertRaisesRegex(RuntimeError, 'Não há esquema'):
            descobrir_origem(ex)
        self.assertEqual(len(self.consultas),1)

    def test_data_custo_e_cnpj_preservados(self):
        registros={
            'fornecedores':[dict(id_fornecedor=1,nome='Fornecedor',cnpj='01234567000189',telefone='27999999999',email='teste@example.com')],
            'equipamentos':[dict(id_equipamento=1,id_fornecedor=1,nome='Equipamento',modelo='Modelo',numero_serie='S-1',data_aquisicao='2024-02-10T00:00:00')],
            'manutencoes':[dict(id_manutencao=1,id_equipamento=1,data_manutencao='2026-11-17T12:30:00',tipo_manutencao='Preventiva',status='Concluida',descricao='Teste com aspas: d\'água',custo=280.5)]}
        with redirect_stdout(io.StringIO()):
            dados=ler_oracle(self.executor(registros))
        self.assertEqual(dados['equipamentos'][0]['data_aquisicao'],datetime(2024,2,10))
        self.assertEqual(dados['fornecedores'][0]['cnpj'],'01234567000189')
        self.assertEqual(dados['manutencoes'][0]['custo'],280.5)

    def test_colunas_informadas_pelo_catalogo_sao_delimitadas(self):
        with redirect_stdout(io.StringIO()):
            ler_oracle(self.executor())
        self.assertIn("'status' VALUE \"STATUS\"",self.consultas[-1])
        self.assertIn('ORDER BY "ID_MANUTENCAO";',self.consultas[-1])
