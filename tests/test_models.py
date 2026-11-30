"""Testes unitários dos modelos (dataclasses e to_dict)."""

import pytest

from czarsinm import (
    Amostra,
    AmostraFisica,
    AmostraQuimica,
    AnaliseSolo,
    AnaliseSoloFisica,
    AnaliseSoloQuimica,
    CoberturaSolo,
    Cultura,
    CulturaAlvo,
    DadoGleba,
    Indice,
    InterpretacaoCoberturaSolo,
    InterpretacaoCultura,
    InterpretacaoManejo,
    Manejo,
    Operacao,
    Producao,
    Propriedade,
    Produtor,
    SensoriamentoRemoto,
    Talhao,
    TipoOperacao,
    TIPO_AMOSTRAGEM_GRADE_REGULAR,
    TIPO_AMOSTRAGEM_ZONA_HOMOGENEA,
)
from czarsinm.models import _remove_none


# ---------------------------------------------------------------------------
# _remove_none
# ---------------------------------------------------------------------------

class TestRemoveNone:
    def test_remove_top_level_none(self):
        assert _remove_none({"a": 1, "b": None}) == {"a": 1}

    def test_preserve_falsy_non_none(self):
        result = _remove_none({"zero": 0, "vazio": "", "falso": False, "nulo": None})
        assert result == {"zero": 0, "vazio": "", "falso": False}

    def test_recursive_dict(self):
        d = {"outer": {"inner": None, "val": 42}}
        assert _remove_none(d) == {"outer": {"val": 42}}

    def test_list_with_dicts(self):
        d = {"items": [{"a": 1, "b": None}, {"a": 2}]}
        assert _remove_none(d) == {"items": [{"a": 1}, {"a": 2}]}

    def test_empty_dict(self):
        assert _remove_none({}) == {}


# ---------------------------------------------------------------------------
# Produtor
# ---------------------------------------------------------------------------

class TestProdutor:
    def test_to_dict_com_nome(self, produtor):
        d = produtor.to_dict()
        assert d == {"cpf": "68122528082", "nome": "Produtor Teste"}

    def test_to_dict_sem_nome(self):
        p = Produtor(cpf="68122528082")
        d = p.to_dict()
        assert d == {"cpf": "68122528082"}
        assert "nome" not in d


# ---------------------------------------------------------------------------
# Propriedade
# ---------------------------------------------------------------------------

class TestPropriedade:
    def test_to_dict_com_cnpj(self, propriedade):
        d = propriedade.to_dict()
        assert d["nome"] == "Fazenda Teste"
        assert d["cnpj"] == "54194116000138"
        assert "codigoCar" in d
        assert "codigoIbge" in d
        assert "poligono" in d

    def test_to_dict_sem_cnpj(self):
        p = Propriedade(
            nome="Fazenda",
            codigoCar="MT-0000000-AAA",
            codigoIbge="1234567",
            poligono="POLYGON ((0 0, 1 0, 0 0))",
        )
        d = p.to_dict()
        assert "cnpj" not in d


# ---------------------------------------------------------------------------
# Talhao
# ---------------------------------------------------------------------------

class TestTalhao:
    def test_to_dict(self, talhao):
        d = talhao.to_dict()
        assert d["area"] == 32.0
        assert d["tipoProdutor"] == "Proprietário"
        assert d["plantioContorno"] == 1
        assert "poligono" in d


# ---------------------------------------------------------------------------
# Manejo
# ---------------------------------------------------------------------------

class TestManejo:
    def test_to_dict_estrutura(self, manejo):
        d = manejo.to_dict()
        assert d["data"] == "2022-09-01"
        assert d["operacao"] == {"nomeOperacao": "Revolvimento do solo"}
        assert d["tipoOperacao"] == {"tipo": "ARAÇÃO"}


# ---------------------------------------------------------------------------
# CoberturaSolo
# ---------------------------------------------------------------------------

class TestCoberturaSolo:
    def test_to_dict(self):
        c = CoberturaSolo(dataAvaliacao="2023-01-01", porcentualPalhada=50)
        assert c.to_dict() == {"dataAvaliacao": "2023-01-01", "porcentualPalhada": 50}


# ---------------------------------------------------------------------------
# Producao
# ---------------------------------------------------------------------------

class TestProducao:
    def test_producao_passada_inclui_datas(self, producao_passada):
        d = producao_passada.to_dict()
        assert d["cultura"] == {"codigo": "001"}
        assert d["ilp"] is False
        assert d["dataPlantio"] == "2022-10-01"
        assert d["dataColheita"] == "2023-01-10"
        assert "dataPrevisaoPlantio" not in d
        assert "dataPrevisaoColheita" not in d

    def test_producao_futura_omite_datas_passadas(self, producao_futura):
        d = producao_futura.to_dict()
        assert d["dataPrevisaoPlantio"] == "2026-10-01"
        assert d["dataPrevisaoColheita"] == "2027-01-10"
        assert "dataPlantio" not in d
        assert "dataColheita" not in d

    def test_ilp_default_false(self):
        p = Producao(cultura=Cultura(codigo="001"))
        assert p.to_dict()["ilp"] is False


# ---------------------------------------------------------------------------
# DadoGleba
# ---------------------------------------------------------------------------

class TestDadoGleba:
    def test_to_dict_chaves_presentes(self, dado_gleba):
        d = dado_gleba.to_dict()
        assert set(d.keys()) == {"produtor", "propriedade", "talhao", "manejos", "coberturas", "producoes"}

    def test_manejos_e_producoes_sao_listas(self, dado_gleba):
        d = dado_gleba.to_dict()
        assert isinstance(d["manejos"], list)
        assert isinstance(d["producoes"], list)
        assert len(d["manejos"]) == 1
        assert len(d["producoes"]) == 2


# ---------------------------------------------------------------------------
# Amostra
# ---------------------------------------------------------------------------

class TestAmostra:
    def test_to_dict_sem_campos_opcionais(self, amostra):
        d = amostra.to_dict()
        assert "phcacl2" not in d
        assert "fosforoResina" not in d
        assert "areia" not in d
        assert "silte" not in d
        assert "argila" not in d
        assert "pontoColeta" not in d
        assert d["longitude"] == -47.108493
        assert d["latitude"] == -22.811532
        assert d["camada"] == "00_020"

    def test_to_dict_com_campos_opcionais(self, amostra):
        amostra.phcacl2 = 5.1
        amostra.fosforoResina = 2.3
        amostra.arilsulfatase = 100.0
        amostra.betaGlicosidase = 50.0
        amostra.densidadeSolo = 1.2
        d = amostra.to_dict()
        assert d["phcacl2"] == 5.1
        assert d["fosforoResina"] == 2.3
        assert d["arilsulfatase"] == 100.0
        assert d["densidadeSolo"] == 1.2


# ---------------------------------------------------------------------------
# AmostraQuimica — grafia da beta-glicosidase (#261 / v6.2026)
# ---------------------------------------------------------------------------

class TestBetaGlicosidase:
    def _amostra(self, **kwargs):
        base = dict(
            cpfResponsavelColeta="21750077078",
            dataColeta="2024-09-17",
            longitude=-47.1,
            latitude=-22.8,
            camada="00_020",
            calcio=0.9, magnesio=0.8, potassio=59.9,
            aluminio=0.36, acidezPotencial=5.0, enxofre=6.4, mos=10.8,
        )
        base.update(kwargs)
        return AmostraQuimica(**base)

    def test_v1_envia_as_duas_grafias(self):
        """O v1 leva canônica + legada: a produção ainda só conhece a legada."""
        d = self._amostra(betaGlicosidase=50.0).to_dict("v1")
        assert d["betaGlicosidase"] == 50.0
        assert d["betaGlicosidade"] == 50.0

    def test_v2_envia_apenas_a_canonica(self):
        d = self._amostra(betaGlicosidase=50.0).to_dict("v2")
        assert d["betaGlicosidase"] == 50.0
        assert "betaGlicosidade" not in d

    def test_grafia_legada_alimenta_a_canonica_com_aviso(self):
        with pytest.deprecated_call():
            amostra = self._amostra(betaGlicosidade=50.0)
        assert amostra.betaGlicosidase == 50.0
        assert amostra.to_dict("v2")["betaGlicosidase"] == 50.0

    def test_grafias_conflitantes_levantam_erro(self):
        with pytest.raises(ValueError, match="valores diferentes"):
            self._amostra(betaGlicosidase=50.0, betaGlicosidade=70.0)

    def test_omitida_nao_aparece_em_nenhum_contrato(self):
        for contrato in ("v1", "v2"):
            d = self._amostra().to_dict(contrato)
            assert "betaGlicosidase" not in d
            assert "betaGlicosidade" not in d

    def test_contrato_invalido(self):
        with pytest.raises(ValueError, match="não reconhecido"):
            self._amostra().to_dict("v3")


# ---------------------------------------------------------------------------
# AnaliseSolo (payload combinado, exclusivo do v1)
# ---------------------------------------------------------------------------

class TestAnaliseSolo:
    def test_to_dict_com_cpf_e_cnpj(self, analise_solo):
        d = analise_solo.to_dict()
        assert d["cpfProdutor"] == "68122528082"
        assert d["cnpjPropriedade"] == "54194116000138"
        # A chave legada "cnpj" não é mais emitida: dev/hml/prd já aceitam a canônica.
        assert "cnpj" not in d
        assert isinstance(d["amostrasQuimicas"], list)
        assert len(d["amostrasQuimicas"]) == 1
        assert len(d["amostrasFisicas"]) == 1

    def test_to_dict_sem_cpf_e_cnpj(self, amostra, amostra_fisica):
        a = AnaliseSolo(amostrasQuimicas=[amostra], amostrasFisicas=[amostra_fisica])
        d = a.to_dict()
        assert "cpfProdutor" not in d
        assert "cnpjPropriedade" not in d
        assert "cnpj" not in d

    def test_combinado_exige_amostra_fisica(self, amostra):
        with pytest.raises(ValueError, match="ao menos uma amostra física"):
            AnaliseSolo(amostrasQuimicas=[amostra]).to_dict()

    def test_combinado_nao_existe_no_v2(self, analise_solo):
        with pytest.raises(ValueError, match="não existe no contrato v2"):
            analise_solo.to_dict("v2")

    def test_separar_devolve_as_duas_metades(self, amostra, amostra_fisica):
        a = AnaliseSolo(
            amostrasQuimicas=[amostra],
            amostrasFisicas=[amostra_fisica],
            cpfProdutor="68122528082",
            cnpjPropriedade="54194116000138",
            cnpjLaboratorio="13610724000107",
        )
        quimica, fisica = a.separar()
        assert quimica.amostrasQuimicas == [amostra]
        assert quimica.cnpjLaboratorio == "13610724000107"
        assert fisica is not None
        assert fisica.amostrasFisicas == [amostra_fisica]
        assert fisica.cpfProdutor == "68122528082"

    def test_separar_sem_amostras_fisicas(self, amostra):
        quimica, fisica = AnaliseSolo(amostrasQuimicas=[amostra]).separar()
        assert quimica.amostrasQuimicas == [amostra]
        assert fisica is None


# ---------------------------------------------------------------------------
# AnaliseSoloQuimica / AnaliseSoloFisica (endpoints por tipo)
# ---------------------------------------------------------------------------

class TestAnaliseSoloPorTipo:
    def test_quimica_v1(self, amostra):
        a = AnaliseSoloQuimica(
            amostrasQuimicas=[amostra],
            cpfProdutor="68122528082",
            cnpjPropriedade="54194116000138",
        )
        d = a.to_dict("v1")
        assert d["cpfProdutor"] == "68122528082"
        assert d["cnpjPropriedade"] == "54194116000138"
        assert len(d["amostrasQuimicas"]) == 1
        assert "amostrasFisicas" not in d

    def test_fisica_v1(self, amostra_fisica):
        a = AnaliseSoloFisica(amostrasFisicas=[amostra_fisica], cpfProdutor="68122528082")
        d = a.to_dict("v1")
        assert len(d["amostrasFisicas"]) == 1
        assert "amostrasQuimicas" not in d

    def test_v2_exige_cnpj_laboratorio(self, amostra):
        a = AnaliseSoloQuimica(amostrasQuimicas=[amostra], cpfProdutor="68122528082")
        with pytest.raises(ValueError, match="cnpjLaboratorio"):
            a.to_dict("v2")

    def test_v2_com_cnpj_laboratorio(self, amostra):
        a = AnaliseSoloQuimica(
            amostrasQuimicas=[amostra],
            cpfProdutor="68122528082",
            cnpjLaboratorio="13610724000107",
        )
        d = a.to_dict("v2")
        assert d["cnpjLaboratorio"] == "13610724000107"

    def test_v1_nao_exige_cnpj_laboratorio(self, amostra_fisica):
        d = AnaliseSoloFisica(
            amostrasFisicas=[amostra_fisica], cpfProdutor="68122528082"
        ).to_dict("v1")
        assert "cnpjLaboratorio" not in d


# ---------------------------------------------------------------------------
# Indice
# ---------------------------------------------------------------------------

class TestIndice:
    def test_to_dict(self):
        i = Indice(
            codigoSatelite="S01",
            longitude=-47.1,
            latitude=-22.8,
            data="2021-01-17",
            ndvi=0.5363,
            ndti=0.3363,
        )
        d = i.to_dict()
        assert d["codigoSatelite"] == "S01"
        assert d["longitude"] == -47.1
        assert d["latitude"] == -22.8
        assert d["ndvi"] == 0.5363
        assert d["ndti"] == 0.3363


# ---------------------------------------------------------------------------
# SensoriamentoRemoto
# ---------------------------------------------------------------------------

class TestSensoriamentoRemoto:
    def test_to_dict_chaves_obrigatorias(self, sensoriamento_remoto):
        d = sensoriamento_remoto.to_dict()
        for chave in ("dataInicial", "dataFinal", "declividadeMedia",
                      "plantioContorno", "terraceamento",
                      "codigoSateliteDeclividadeMedia", "indices"):
            assert chave in d

    def test_to_dict_campos_opcionais_presentes(self, sensoriamento_remoto):
        d = sensoriamento_remoto.to_dict()
        assert d["cpfProdutor"] == "68122528082"
        assert d["cnpjPropriedade"] == "54194116000138"
        # A chave legada "cnpj" não é mais emitida: dev/hml/prd já aceitam a canônica.
        assert "cnpj" not in d
        assert d["codigoSatelitePlantioContorno"] == "S08"
        assert d["codigoSateliteTerraceamento"] == "S07"

    def test_to_dict_cnpj_empresa_sensoriamento(self):
        sr = SensoriamentoRemoto(
            dataInicial="2021-01-01",
            dataFinal="2024-01-01",
            declividadeMedia=30,
            plantioContorno=0,
            terraceamento=0,
            codigoSateliteDeclividadeMedia="S09",
            cnpjEmpresaSensoriamento="12345678000195",
            indices=[Indice("S01", -47.1, -22.8, "2021-01-17", 0.5, 0.3)],
        )
        d = sr.to_dict()
        assert d["cnpjEmpresaSensoriamento"] == "12345678000195"

    def test_to_dict_sem_opcionais(self):
        sr = SensoriamentoRemoto(
            dataInicial="2021-01-01",
            dataFinal="2024-01-01",
            declividadeMedia=30,
            plantioContorno=0,
            terraceamento=0,
            codigoSateliteDeclividadeMedia="S09",
            indices=[
                Indice(
                    codigoSatelite="S01",
                    longitude=-47.1,
                    latitude=-22.8,
                    data="2021-01-17",
                    ndvi=0.5,
                    ndti=0.3,
                )
            ],
        )
        d = sr.to_dict()
        assert "cpfProdutor" not in d
        assert "cnpjPropriedade" not in d
        assert "cnpj" not in d
        assert "cnpjEmpresaSensoriamento" not in d
        assert "codigoSatelitePlantioContorno" not in d
        assert "codigoSateliteTerraceamento" not in d

    def test_interpretacoes_vazias_por_padrao(self):
        sr = SensoriamentoRemoto(
            dataInicial="2021-01-01",
            dataFinal="2024-01-01",
            declividadeMedia=30,
            plantioContorno=0,
            terraceamento=0,
            codigoSateliteDeclividadeMedia="S09",
            indices=[
                Indice("S01", 0.0, 0.0, "2021-01-01", 0.5, 0.3)
            ],
        )
        d = sr.to_dict()
        assert d["interpretacoesCoberturaSolo"] == []
        assert d["interpretacoesCultura"] == []
        assert d["interpretacoesManejo"] == []


# ---------------------------------------------------------------------------
# Cultura-alvo e DadoGleba nos contratos v1/v2
# ---------------------------------------------------------------------------

class TestCulturaAlvo:
    def test_construtores(self):
        assert CulturaAlvo.soja("2026-10-01", "2027-01-10").cultura.codigo == "001"
        assert CulturaAlvo.milho("2026-10-01", "2027-02-15").cultura.codigo == "002"
        assert CulturaAlvo.de_nome(" Milho ", "2026-10-01", "2027-02-15").cultura.codigo == "002"

    def test_nome_desconhecido(self):
        with pytest.raises(ValueError, match="não reconhecida"):
            CulturaAlvo.de_nome("trigo", "2026-10-01", "2027-01-10")

    def test_codigo_fora_do_alvo(self):
        with pytest.raises(ValueError, match="não é alvo"):
            CulturaAlvo(Cultura("072"), "2026-10-01", "2027-01-10")

    def test_to_dict(self):
        d = CulturaAlvo.milho("2026-10-01", "2027-02-15", ilp=True).to_dict()
        assert d == {
            "cultura": {"codigo": "002"},
            "dataPrevisaoPlantio": "2026-10-01",
            "dataPrevisaoColheita": "2027-02-15",
            "ilp": True,
        }


class TestDadoGlebaContratos:
    @pytest.fixture
    def gleba_milho(self, dado_gleba, producao_passada):
        dado_gleba.producoes = [producao_passada]
        dado_gleba.culturaAlvo = CulturaAlvo.milho("2026-10-01", "2027-02-15")
        return dado_gleba

    def test_v1_sem_cultura_alvo_inalterado(self, dado_gleba):
        d = dado_gleba.to_dict()
        assert "culturaAlvo" not in d
        assert len(d["producoes"]) == len(dado_gleba.producoes)

    def test_v1_cultura_alvo_vira_producao_atual(self, gleba_milho):
        d = gleba_milho.to_dict("v1")
        assert "culturaAlvo" not in d
        atual = d["producoes"][-1]
        assert atual["cultura"] == {"codigo": "002"}
        assert atual["dataPrevisaoPlantio"] == "2026-10-01"
        assert atual["dataPrevisaoColheita"] == "2027-02-15"

    def test_v2_cultura_alvo_declarada(self, gleba_milho):
        d = gleba_milho.to_dict("v2")
        assert d["culturaAlvo"]["cultura"] == {"codigo": "002"}
        assert len(d["producoes"]) == 1
        assert "dataPrevisaoPlantio" not in d["producoes"][0]

    def test_v2_promove_producao_atual(self, dado_gleba):
        d = dado_gleba.to_dict("v2")
        assert d["culturaAlvo"]["cultura"] == {"codigo": "001"}
        assert d["culturaAlvo"]["dataPrevisaoPlantio"] == "2026-10-01"
        assert all("dataPrevisaoPlantio" not in p for p in d["producoes"])

    def test_v2_unica_producao_promovida_falha(self, dado_gleba):
        atual = [p for p in dado_gleba.producoes if p.dataPrevisaoPlantio and p.dataPrevisaoColheita]
        dado_gleba.producoes = atual
        assert dado_gleba.to_dict("v1")["producoes"]
        with pytest.raises(ValueError, match="ao menos uma produção no histórico"):
            dado_gleba.to_dict("v2")

    def test_v2_cultura_alvo_sem_historico_falha(self, gleba_milho):
        gleba_milho.producoes = []
        with pytest.raises(ValueError, match="ao menos uma produção no histórico"):
            gleba_milho.to_dict("v2")

    def test_v2_sem_alvo_falha(self, dado_gleba, producao_passada):
        dado_gleba.producoes = [producao_passada]
        with pytest.raises(ValueError, match="exige culturaAlvo"):
            dado_gleba.to_dict("v2")

    def test_v2_producao_atual_fora_do_alvo_falha(self, dado_gleba, producao_passada):
        dado_gleba.producoes = [producao_passada, Producao(
            cultura=Cultura("085"), dataPrevisaoPlantio="2026-05-01", dataPrevisaoColheita="2026-09-01")]
        with pytest.raises(ValueError, match="não é alvo"):
            dado_gleba.to_dict("v2")

    @pytest.mark.parametrize("contrato", ["v1", "v2"])
    def test_alvo_declarado_duas_vezes_falha(self, dado_gleba, contrato):
        dado_gleba.culturaAlvo = CulturaAlvo.soja("2026-10-01", "2027-01-10")
        with pytest.raises(ValueError, match="só o histórico"):
            dado_gleba.to_dict(contrato)


# ---------------------------------------------------------------------------
# Paridade com o contrato da API: tipoAmostragem, idExterno, cultura, opcionais
# ---------------------------------------------------------------------------

class TestTipoAmostragem:
    @pytest.mark.parametrize("contrato", ["v1", "v2"])
    def test_quimica_emite_quando_informado(self, amostra, contrato):
        a = AnaliseSoloQuimica(amostrasQuimicas=[amostra], cnpjLaboratorio="54194116000138",
                               tipoAmostragem=TIPO_AMOSTRAGEM_ZONA_HOMOGENEA)
        assert a.to_dict(contrato)["tipoAmostragem"] == "ZONA_HOMOGENEA"

    def test_omitido_quando_ausente(self, analise_solo):
        assert "tipoAmostragem" not in analise_solo.to_dict()

    def test_fisica_e_combinada(self, amostra, amostra_fisica):
        f = AnaliseSoloFisica(amostrasFisicas=[amostra_fisica], tipoAmostragem=TIPO_AMOSTRAGEM_GRADE_REGULAR)
        assert f.to_dict()["tipoAmostragem"] == "GRADE_REGULAR"
        c = AnaliseSolo(amostrasQuimicas=[amostra], amostrasFisicas=[amostra_fisica],
                        tipoAmostragem=TIPO_AMOSTRAGEM_ZONA_HOMOGENEA)
        assert c.to_dict()["tipoAmostragem"] == "ZONA_HOMOGENEA"

    def test_separar_propaga(self, amostra, amostra_fisica):
        c = AnaliseSolo(amostrasQuimicas=[amostra], amostrasFisicas=[amostra_fisica],
                        tipoAmostragem=TIPO_AMOSTRAGEM_ZONA_HOMOGENEA)
        q, f = c.separar()
        assert q.tipoAmostragem == f.tipoAmostragem == "ZONA_HOMOGENEA"

    def test_valor_invalido_falha(self, amostra):
        a = AnaliseSoloQuimica(amostrasQuimicas=[amostra], tipoAmostragem="GRADE")
        with pytest.raises(ValueError, match="GRADE_REGULAR"):
            a.to_dict()


CAR = "MT-5107248-1025F299474640148FE845C7A0B62635"


class TestCodigoCarAnalise:
    """zarc-nm#461: o vínculo da análise ao talhão é pelo CAR da propriedade."""

    @pytest.mark.parametrize("contrato", ["v1", "v2"])
    def test_quimica_emite_quando_informado(self, amostra, contrato):
        a = AnaliseSoloQuimica(amostrasQuimicas=[amostra], cnpjLaboratorio="54194116000138",
                               codigoCar=CAR)
        assert a.to_dict(contrato)["codigoCar"] == CAR

    @pytest.mark.parametrize("contrato", ["v1", "v2"])
    def test_fisica_emite_quando_informado(self, amostra_fisica, contrato):
        f = AnaliseSoloFisica(amostrasFisicas=[amostra_fisica], cnpjLaboratorio="54194116000138",
                              codigoCar=CAR)
        assert f.to_dict(contrato)["codigoCar"] == CAR

    def test_combinada_emite_quando_informado(self, amostra, amostra_fisica):
        c = AnaliseSolo(amostrasQuimicas=[amostra], amostrasFisicas=[amostra_fisica], codigoCar=CAR)
        assert c.to_dict()["codigoCar"] == CAR

    def test_omitido_quando_ausente(self, analise_solo):
        assert "codigoCar" not in analise_solo.to_dict()

    def test_separar_propaga(self, amostra, amostra_fisica):
        c = AnaliseSolo(amostrasQuimicas=[amostra], amostrasFisicas=[amostra_fisica], codigoCar=CAR)
        q, f = c.separar()
        assert q.codigoCar == f.codigoCar == CAR

    def test_posicionais_existentes_nao_mudam(self, amostra):
        # codigoCar entra no fim: quem passa os campos antigos por posição não é afetado.
        a = AnaliseSoloQuimica([amostra], "68122528082", "54194116000138")
        assert a.cpfProdutor == "68122528082"
        assert a.cnpjPropriedade == "54194116000138"
        assert a.codigoCar is None


class TestTalhaoIdExterno:
    def test_emitido_quando_informado(self):
        t = Talhao(poligono="POLYGON EMPTY", area=10.0, tipoProdutor="Proprietário", idExterno="TALHAO-7")
        assert t.to_dict()["idExterno"] == "TALHAO-7"
        assert "plantioContorno" not in t.to_dict()

    def test_vazio_e_emitido_para_remover(self):
        t = Talhao(poligono="POLYGON EMPTY", area=10.0, tipoProdutor="Proprietário", plantioContorno=0, idExterno="")
        assert t.to_dict()["idExterno"] == ""

    def test_acima_de_100_caracteres_falha(self):
        with pytest.raises(ValueError, match="100"):
            Talhao(poligono="POLYGON EMPTY", area=10.0, tipoProdutor="Proprietário", idExterno="x" * 101)


class TestInterpretacaoCultura:
    def test_cultura_opcional(self):
        i = InterpretacaoCultura(tipoCultivo="Cultivo de 1ª safra", dataInicio="2025-10-01", dataFim="2026-02-01")
        assert "cultura" not in i.to_dict()

    def test_cultura_emitida(self):
        i = InterpretacaoCultura(tipoCultivo="Cultivo de 1ª safra", dataInicio="2025-10-01",
                                 dataFim="2026-02-01", cultura="Soja")
        assert i.to_dict()["cultura"] == "Soja"


class TestCamposOpcionaisNaApi:
    def test_propriedade_so_com_car(self):
        p = Propriedade(codigoCar="MT-5107248-1025F299474640148FE845C7A0B62635")
        assert p.to_dict() == {"codigoCar": "MT-5107248-1025F299474640148FE845C7A0B62635"}

    def test_propriedade_posicional_continua_valida(self):
        p = Propriedade("Fazenda", "MT-5107248-1025F299474640148FE845C7A0B62635", "3509502", "POLYGON EMPTY")
        assert p.to_dict()["nome"] == "Fazenda"

    def test_propriedade_sem_car_falha(self):
        with pytest.raises(TypeError, match="codigoCar"):
            Propriedade(nome="Fazenda")

    def test_manejo_sem_tipo_operacao(self):
        m = Manejo(data="2025-09-01", operacao=Operacao(nomeOperacao="Revolvimento do solo"))
        assert "tipoOperacao" not in m.to_dict()

    def test_amostra_quimica_sem_responsavel(self, amostra):
        amostra.cpfResponsavelColeta = None
        assert "cpfResponsavelColeta" not in amostra.to_dict()

    def test_amostra_quimica_sem_obrigatorio_falha(self):
        with pytest.raises(TypeError, match="calcio"):
            AmostraQuimica(dataColeta="2025-09-17", longitude=-47.0, latitude=-22.0, camada="00_020",
                           magnesio=1, potassio=1, aluminio=1, acidezPotencial=1, enxofre=1, mos=1)

    def test_sensoriamento_sem_opcionais(self, sensoriamento_remoto):
        sensoriamento_remoto.declividadeMedia = None
        sensoriamento_remoto.plantioContorno = None
        sensoriamento_remoto.terraceamento = None
        d = sensoriamento_remoto.to_dict()
        assert not {"declividadeMedia", "plantioContorno", "terraceamento"} & d.keys()

    def test_sensoriamento_sem_indices_falha(self):
        with pytest.raises(TypeError, match="indices"):
            SensoriamentoRemoto(dataInicial="2025-01-01", dataFinal="2025-12-31",
                                codigoSateliteDeclividadeMedia="S09")
