from fastapi import FastAPI, Request, Response
import xml.etree.ElementTree as ET
from cryptography.fernet import Fernet #Precisamos disso agora para abrir o pacote

app = FastAPI()#instancia da classe fastapi

#Configuração da chave para descriptografar o pacote recebido
CHAVE = b'gQjWMxR1yO4Y4q3GZ7jK8L9mN0pQ5sT2uV3wX6zA8Bc='
cipher = Fernet(CHAVE)

#Simulação de banco de dados em memória, memoria sem persistencia
BANCO = {}

#Endpoint único, já que sistemas legados utilizavam apenas um post por exemplo
@app.post("/legado")
async def legado(request: Request):
    #Lê o corpo criptografado
    body_encrypted = await request.body()
    
    try:
        #Descriptografa o pacote inteiro para obter o XML original
        xml_decrypted = cipher.decrypt(body_encrypted).decode()
        root = ET.fromstring(xml_decrypted)
    except:
        return Response("<erro>Falha na descriptografia</erro>", media_type="application/xml")
    
    #Processa e descobre qual ação tomar baseado na TAG do XML
    acao = root.tag
    
    #CADASTRO de cliente
    if acao == 'cadastro':
        id_c = root.find('id').text
        nome = root.find('nome').text
        cpf_limpo = root.find('cpf').text 
        
        #Criptografa o CPF novamente APENAS para salvar no banco (segurança em repouso)
        cpf_secret = cipher.encrypt(cpf_limpo.encode()).decode()
        
        BANCO[id_c] = {'nome': nome, 'cpf': cpf_secret}
        
        #Responde com XML de sucesso
        xml_resp = f"<resp><status>OK</status><msg>Cliente {id_c} salvo</msg></resp>"
        return Response(content=xml_resp, media_type="application/xml")

    #CONSULTA de cliente
    elif acao == 'consulta':
        id_c = root.find('id').text
        cliente = BANCO.get(id_c)
        
        if cliente:
            #Retorna os dados em XML (mantendo o CPF criptografado que veio do banco)
            xml_resp = f"<cliente><id>{id_c}</id><nome>{cliente['nome']}</nome><cpf>{cliente['cpf']}</cpf></cliente>"
        else:
            xml_resp = "<erro>Cliente nao existe</erro>"
            
        return Response(content=xml_resp, media_type="application/xml")

if __name__ == "__main__":
    import uvicorn
    print("Sistema Legado (XML) rodando na porta 5001")
    uvicorn.run(app, host="127.0.0.1", port=5001)