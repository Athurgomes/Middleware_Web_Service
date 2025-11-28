import requests
import xml.etree.ElementTree as ET
from fastapi import FastAPI, HTTPException, Header, Depends
from pydantic import BaseModel
from cryptography.fernet import Fernet

#aqui estamos instanciando a classe fastapi, o gerente do nosso projeto
app = FastAPI(title="Middleware Web Service", description="API REST para o Cliente")

#Usamos AES (Simétrico) através da biblioteca Fernet
CHAVE = b'gQjWMxR1yO4Y4q3GZ7jK8L9mN0pQ5sT2uV3wX6zA8Bc=' #A chave definida é fixa
cipher = Fernet(CHAVE)

def encriptar(texto):
    """Criptografa dados sensíveis antes de enviar ao legado"""
    return cipher.encrypt(texto.encode()).decode()

def decriptar(texto_cifrado):
    """Descriptografa a resposta do legado para mostrar ao cliente"""
    return cipher.decrypt(texto_cifrado.encode()).decode()

#Mecanismo simples de autenticação
def verificar_auth(authorization: str = Header(None)):
    """Verifica se o cliente enviou o Token correto no Header"""
    if authorization != "Bearer 12345":
        raise HTTPException(status_code=401, detail="Token invalido ou ausente")
    return authorization

#Validação automática do JSON de entrada
class ClienteInput(BaseModel):
    id: str
    nome: str
    cpf: str

#Nossos endpoints
@app.post("/api/clientes", dependencies=[Depends(verificar_auth)])
def criar_cliente(cliente: ClienteInput):
    #Transformamos o JSON recebido em XML para o legado (Dados ainda limpos aqui)
    xml_raw = f"""
    <cadastro>
        <id>{cliente.id}</id>
        <nome>{cliente.nome}</nome>
        <cpf>{cliente.cpf}</cpf>
    </cadastro>
    """

    #Criptografamos TODO o XML (Túnel seguro) antes de enviar
    xml_encrypted = encriptar(xml_raw)
    
    #Envia pacote criptografado para a porta 5001 (Sistema Legado)
    try:
        resp = requests.post("http://127.0.0.1:5001/legado", data=xml_encrypted)
    except:
        raise HTTPException(status_code=502, detail="Erro ao conectar no Sistema Legado")
        
    #Pegamos a resposta e convertemos o XML de volta para JSON
    root = ET.fromstring(resp.content)
    return {"status": root.find('status').text, "msg": root.find('msg').text}

@app.get("/api/clientes/{id_cliente}", dependencies=[Depends(verificar_auth)])
def consultar_cliente(id_cliente: str):
    #Monta XML de consulta
    xml_raw = f"""
    <consulta>
        <id>{id_cliente}</id>
    </consulta>
    """
    
    #Criptografa o XML inteiro da consulta também
    xml_encrypted = encriptar(xml_raw)
    
    #Envia o xml criptografado para o legado
    try:
        resp = requests.post("http://127.0.0.1:5001/legado", data=xml_encrypted)
    except:
        raise HTTPException(status_code=502, detail="Erro ao conectar no Sistema Legado")

    root = ET.fromstring(resp.content)
    
    if root.tag == 'erro':
        raise HTTPException(status_code=404, detail="Cliente nao encontrado")
    
    #O legado devolve o CPF criptografado. Nós descriptografamos aqui
    cpf_real = decriptar(root.find('cpf').text)
    
    #retorna o json montado de volta
    return {
        "id": root.find('id').text,
        "nome": root.find('nome').text,
        "cpf": cpf_real
    }

if __name__ == "__main__":
    import uvicorn
    print("Middleware rodando na porta 5000")
    uvicorn.run(app, host="127.0.0.1", port=5000)