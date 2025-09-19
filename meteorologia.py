"""Este arquivo contém um script para buscar e exibir dados meteorológicos de cidades específicas utilizando a API Open-Meteo.
O script suporta as seguintes funcionalidades:
- Consulta de dados meteorológicos atuais e diários (temperatura máxima e mínima) para cidades pré-definidas.
- Manipulação de erros de rede e validação de cidades suportadas.
- Exibição de um resumo formatado dos dados meteorológicos para cada cidade.
O dicionário `CIDADES` define as cidades suportadas e suas respectivas coordenadas geográficas.
A função `buscar_meteorologia` realiza a requisição HTTP para a API Open-Meteo e retorna os dados meteorológicos em formato de dicionário.
A função `imprimir_resumo` exibe os dados meteorológicos de forma legível no console.
O bloco `if __name__ == "__main__":` itera sobre as cidades suportadas, busca os dados meteorológicos e exibe o resumo no console."""
import json  # Importa o módulo para manipulação de dados JSON
from urllib import request, parse, error  # Importa módulos para requisições HTTP e manipulação de URLs

# Dicionário com as cidades suportadas e suas coordenadas geográficas
CIDADES = {
    "santos": {"latitude": -23.9608, "longitude": -46.3336},
    "sao_paulo": {"latitude": -23.5505, "longitude": -46.6333},
}

# URL base da API Open-Meteo
BASE_URL = "https://api.open-meteo.com/v1/forecast"

def buscar_meteorologia(cidade: str, incluir_diario: bool = True) -> dict:
    """
    Busca dados meteorológicos atuais (e diário opcional) da API Open-Meteo.
    Retorna dicionário já convertido de JSON.
    """
    # Normaliza o nome da cidade para o formato esperado no dicionário
    chave = cidade.lower().replace("ã", "a").replace(" ", "_")
    if chave not in CIDADES:  # Verifica se a cidade está no dicionário
        raise ValueError(f"Cidade não suportada: {cidade}")

    # Obtém as coordenadas da cidade
    coords = CIDADES[chave]
    # Monta os parâmetros da requisição
    params = {
        "latitude": coords["latitude"],  # Latitude da cidade
        "longitude": coords["longitude"],  # Longitude da cidade
        "current_weather": "true",  # Solicita dados meteorológicos atuais
        "timezone": "auto",  # Define o fuso horário automaticamente
    }
    if incluir_diario:  # Adiciona dados diários se solicitado
        params["daily"] = "temperature_2m_max,temperature_2m_min"

    # Constrói a URL completa com os parâmetros codificados
    url = f"{BASE_URL}?{parse.urlencode(params)}"

    try:
        # Faz a requisição HTTP para a API
        with request.urlopen(url, timeout=10) as resp:
            if resp.status != 200:  # Verifica se a resposta foi bem-sucedida
                raise RuntimeError(f"Falha HTTP {resp.status}")
            # Lê e decodifica os dados JSON da resposta
            data = json.loads(resp.read().decode("utf-8"))
            return data  # Retorna os dados como dicionário
    except error.URLError as e:  # Trata erros de rede
        raise RuntimeError(f"Erro de rede: {e}") from e

def imprimir_resumo(cidade: str, dados: dict) -> None:
    # Imprime o nome da cidade
    print(f"\nCidade: {cidade}")
    # Obtém os dados meteorológicos atuais
    cw = dados.get("current_weather", {})
    if cw:  # Verifica se os dados atuais estão disponíveis
        print(f"  Temperatura atual: {cw.get('temperature')}°C")  # Imprime a temperatura atual
        print(f"  Vento: {cw.get('windspeed')} km/h")  # Imprime a velocidade do vento
    # Obtém os dados diários
    daily = dados.get("daily", {})
    if daily:  # Verifica se os dados diários estão disponíveis
        tmax = daily.get("temperature_2m_max", [])  # Obtém a temperatura máxima
        tmin = daily.get("temperature_2m_min", [])  # Obtém a temperatura mínima
        if tmax and tmin:  # Verifica se há dados de temperatura máxima e mínima
            print(f"  Máx hoje: {tmax[0]}°C  |  Mín hoje: {tmin[0]}°C")  # Imprime as temperaturas

if __name__ == "__main__":
    # Itera sobre as cidades para buscar e imprimir os dados meteorológicos
    for nome in ["santos", "sao_paulo"]:
        try:
            # Busca os dados meteorológicos da cidade
            dados = buscar_meteorologia(nome)
            # Imprime o resumo dos dados meteorológicos
            imprimir_resumo(nome, dados)
        except Exception as exc:  # Trata erros durante a execução
            print(f"Erro ao obter {nome}: {exc}")  # Imprime o erro ocorrido