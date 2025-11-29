from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import datetime


app = FastAPI()



class NovoCliente(BaseModel):
    nome: str = Field(..., max_length=20, description="Nome do usuário")
    tipo: str = Field(..., description="Tipo: N para Normal ou P para Prioritário")

    @field_validator('tipo')
    def checar_tipo_atendimento(cls, valor):
        letra = valor.upper()
        if letra not in ('N', 'P'):
            raise ValueError('Apenas N ou P são aceitos.')
        return letra

lista_de_espera: List[dict] = []


@app.post("/fila", status_code=200)
def entrar_na_fila(dados: NovoCliente):
    qtd_na_fila = 0
    for item in lista_de_espera:
        if item['status_atendido'] is False:
            qtd_na_fila += 1
    
    nova_posicao = qtd_na_fila + 1
    
    registro = {
        "posicao": nova_posicao,
        "nome": dados.nome,
        "data_chegada": datetime.now(), 
        "tipo_atendimento": dados.tipo,
        "status_atendido": False 
    }
    
    lista_de_espera.append(registro)
    
    return registro


@app.get("/fila")
def ver_fila_completa():
    resultado = []
    

    for pessoa in lista_de_espera:
        if pessoa['status_atendido'] is False:
            resultado.append({
                "posicao": pessoa['posicao'],
                "nome": pessoa['nome'],
                "data_chegada": pessoa['data_chegada']
            })
            
    return resultado


@app.get("/fila/{id}")
def buscar_cliente(id: int):
    cliente_encontrado = None
    

    for pessoa in lista_de_espera:
        eh_a_posicao_certa = (pessoa['posicao'] == id)
        nao_foi_atendido = (pessoa['status_atendido'] is False)
        
        if eh_a_posicao_certa and nao_foi_atendido:
            cliente_encontrado = {
                "posicao": pessoa['posicao'],
                "nome": pessoa['nome'],
                "data_chegada": pessoa['data_chegada']
            }
            break 
    
    if cliente_encontrado:
        return cliente_encontrado
    else:
        raise HTTPException(status_code=404, detail="Nenhum cliente encontrado nesta posição.")


@app.put("/fila")
def andar_fila():

    for i in range(len(lista_de_espera)):
        cliente = lista_de_espera[i]
        

        if cliente['status_atendido'] is False:
            posicao_atual = cliente['posicao']
            
            if posicao_atual == 1:
                cliente['posicao'] = 0
                cliente['status_atendido'] = True
            else:
                cliente['posicao'] = posicao_atual - 1

    return {"msg": "Fila atualizada."}

@app.delete("/fila/{id}")
def remover_da_fila(id: int):
    indice_para_remover = -1
    
    for i, pessoa in enumerate(lista_de_espera):
        if pessoa['posicao'] == id and pessoa['status_atendido'] is False:
            indice_para_remover = i
            break
    
    if indice_para_remover == -1:
        raise HTTPException(status_code=404, detail="Cliente não existe na fila.")
    
    lista_de_espera.pop(indice_para_remover)
    
    for pessoa in lista_de_espera:
        if pessoa['status_atendido'] is False:
            if pessoa['posicao'] > id:
                pessoa['posicao'] = pessoa['posicao'] - 1
                
    return {"msg": "Cliente removido com sucesso."}