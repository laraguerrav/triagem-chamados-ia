# Avaliação do modelo de ML

## 1. Teste com chamados escritos à mão (o número que importa)

18 chamados escritos de forma diferente dos dados de treino, como um cliente real escreveria.

| Tarefa | Acurácia |
| --- | --- |
| Categoria | 89% |
| Prioridade | 67% |

### Onde o modelo errou

| texto                                                                                           | categoria           | prioridade   | prev_categoria      | prev_prioridade   |
|:------------------------------------------------------------------------------------------------|:--------------------|:-------------|:--------------------|:------------------|
| vcs podem me ajudar a colocar a impressora do bar tb? só quando der                             | Impressão           | Normal       | Impressão           | Alta              |
| queria mudar o valor do x-tudo de 28 pra 30                                                     | Cardápio e cadastro | Normal       | Acesso e conta      | Alta              |
| como coloco a opção de escolher o ponto da carne?                                               | Cardápio e cadastro | Normal       | Cardápio e cadastro | Alta              |
| o cliente disse que pagou no pix mas aqui continua aguardando pagamento, o motoboy tá esperando | Pagamento           | Crítica      | Pagamento           | Alta              |
| preciso dar acesso pro meu gerente                                                              | Acesso e conta      | Normal       | Cardápio e cadastro | Alta              |
| apontei o dns faz 2 dias e ainda não abre                                                       | Domínio             | Normal       | Domínio             | Alta              |

## 2. Teste com dados sintéticos (80/20)

Esses números são **otimistas**: os chamados de teste vêm dos mesmos modelos de frase do treino.

### Categoria

```
                     precision    recall  f1-score   support

     Acesso e conta      1.000     1.000     1.000        32
Cardápio e cadastro      1.000     1.000     1.000        32
            Domínio      1.000     1.000     1.000        30
          Impressão      1.000     1.000     1.000        28
         Integração      1.000     1.000     1.000        29
          Pagamento      1.000     1.000     1.000        29

           accuracy                          1.000       180
          macro avg      1.000     1.000     1.000       180
       weighted avg      1.000     1.000     1.000       180

```

### Prioridade

```
              precision    recall  f1-score   support

        Alta      0.957     0.742     0.835        89
     Crítica      0.694     0.926     0.794        27
      Normal      0.840     0.984     0.906        64

    accuracy                          0.856       180
   macro avg      0.830     0.884     0.845       180
weighted avg      0.876     0.856     0.854       180

```
