# Middleware Web Service com Criptografia e XML

## 1\. Descrição do Projeto

Este projeto implementa um **Middleware Web Service** que atua como intermediário entre clientes externos (REST/JSON) e um **Sistema Legado Simulado** (XML).

O objetivo é garantir a segurança e integridade dos dados através de:

  * **Conversão de Dados:** JSON $\leftrightarrow$ XML.
  * **Criptografia:** Dados sensíveis (CPF) são criptografados com algoritmo **AES (Fernet)** antes de serem enviados ao legado.
  * **Autenticação:** Uso de Token Bearer no cabeçalho.
  * **Arquitetura:** Cliente $\rightarrow$ Middleware (Porta 5000) $\rightarrow$ Sistema Legado (Porta 5001).

## 2\. Tecnologias Utilizadas

  * **Linguagem:** Python 3
  * **Framework Web:** FastAPI
  * **Servidor:** Uvicorn
  * **Bibliotecas:**
      * `requests`: Para comunicação HTTP entre os serviços.
      * `cryptography`: Para implementação da criptografia AES (Fernet).
      * `pydantic`: Para validação de dados JSON.
      * `xml.etree.ElementTree`: Para manipulação de XML.

## 3\. Passo a Passo para Execução

O sistema é composto por dois serviços que devem rodar simultaneamente em **terminais diferentes**.

### Pré-requisitos

Certifique-se de estar com o ambiente virtual ativo e as dependências instaladas:

```bash
# Ativar venv (Mac/Linux)
source venv/bin/activate

# Instalar dependências
pip install fastapi uvicorn requests cryptography
```

### Terminal 1: Sistema Legado (Porta 5001)

Simula o servidor antigo que aceita apenas XML.

```bash
python sistema_legado.py
# Deve aparecer: Uvicorn running on http://127.0.0.1:5001
```

### Terminal 2: Middleware (Porta 5000)

A API REST que será acessada pelo cliente.

```bash
python middleware.py
# Deve aparecer: Uvicorn running on http://127.0.0.1:5000
```

## 4\. Como Testar (Exemplos de Chamadas)

Você pode testar via **Postman** ou acessando a documentação automática (Swagger) em:  
👉 **[http://127.0.0.1:5000/docs](https://www.google.com/search?q=http://127.0.0.1:5000/docs)**

### Autenticação (Obrigatória)

Todos os endpoints exigem o seguinte cabeçalho:

  * **Header:** `Authorization`
  * **Value:** `Bearer 12345`

### A. Cadastrar Cliente (POST)

  * **URL:** `http://127.0.0.1:5000/api/clientes`
  * **Body (JSON):**

<!-- end list -->

```json
{
  "id": "10",
  "nome": "Arthur Teste",
  "cpf": "123.456.789-00"
}
```

  * **Resposta Esperada (JSON):**

<!-- end list -->

```json
{
  "status": "OK",
  "msg": "Cliente 10 salvo"
}
```

### B. Consultar Cliente (GET)

  * **URL:** `http://127.0.0.1:5000/api/clientes/10`
  * **Resposta Esperada (JSON):**

<!-- end list -->

```json
{
  "id": "10",
  "nome": "Arthur Teste",
  "cpf": "123.456.789-00"
}
```

*(Nota: O Middleware recebe o CPF criptografado do legado e o descriptografa antes de exibir).*

## 5\. Exemplos de XML Utilizados (Interno)

O Middleware realiza a conversão automática para estes formatos exigidos pelo legado:

**Requisição de Cadastro (Middleware $\rightarrow$ Legado):**

```xml
<cadastro>
    <id>10</id>
    <nome>Arthur Teste</nome>
    <cpf>gAAAAABn...</cpf> </cadastro>
```

**Resposta de Consulta (Legado $\rightarrow$ Middleware):**

```xml
<cliente>
    <id>10</id>
    <nome>Arthur Teste</nome>
    <cpf>gAAAAABn...</cpf> </cliente>
```
