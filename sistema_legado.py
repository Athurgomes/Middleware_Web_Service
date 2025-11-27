from fastapi import FastAPI, Request, Response
import xml.etree.ElementTree as ET

app = FastAPI()#instancia da classe fastapi

#Simulação de banco de dados em memória, memoria sem persistencia
BANCO = {}

#Endpoint único, já que sistemas legados utilizavam apenas um post por exemplo
@app.post("/legado")
async def legado(request: Request):
    #Lê o corpo da requisição puramente como bytes XML
    body_bytes = await request.body()
    
    #Processa e descobre qual ação tomar baseado na TAG do XML
    root = ET.fromstring(body_bytes.decode())
    acao = root.tag
    
    #CADASTRO de cliente
    if acao == 'cadastro':
        id_c = root.find('id').text
        nome = root.find('nome').text
        #Recebe o CPF já criptografado pelo Middleware e salva assim para maior segurança
        cpf_secret = root.find('cpf').text
        
        BANCO[id_c] = {'nome': nome, 'cpf': cpf_secret}
        
        #Responde com XML de sucesso
        xml_resp = f"<resp><status>OK</status><msg>Cliente {id_c} salvo</msg></resp>"
        return Response(content=xml_resp, media_type="application/xml")

    #CONSULTA de cliente
    elif acao == 'consulta':
        id_c = root.find('id').text
        cliente = BANCO.get(id_c)
        
        if cliente:
            #Retorna os dados em XML (mantendo o CPF criptografado)
            xml_resp = f"<cliente><id>{id_c}</id><nome>{cliente['nome']}</nome><cpf>{cliente['cpf']}</cpf></cliente>"
        else:
            xml_resp = "<erro>Cliente nao existe</erro>"
            
        return Response(content=xml_resp, media_type="application/xml")

if __name__ == "__main__":
    import uvicorn
    print("Sistema Legado (XML) rodando na porta 5001")
    uvicorn.run(app, host="127.0.0.1", port=5001)