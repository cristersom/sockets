# Comparativo de Desempenho em Transferência de Arquivos: TCP vs. UDP

Este projeto consiste em um programa cliente/servidor desenvolvido em Python para realizar a transferência de um arquivo de vídeo e medir o tempo de transmissão. O objetivo principal é comparar o desempenho, a confiabilidade e as implicações de implementação dos protocolos TCP e UDP em uma tarefa prática de transferência de dados.

## Código-Fonte

* `server.py`: Script do servidor, responsável por aguardar conexões, enviar o arquivo e cronometrar a transferência.
* `client.py`: Script do cliente, responsável por solicitar o arquivo via TCP ou UDP, recebê-lo e exibir o tempo de transferência medido pelo servidor.

## Como Executar

### Pré-requisitos
* Python 3.x
* Biblioteca `tqdm`: `pip install tqdm`

### 1. Preparação do Ambiente
a. Clone este repositório para a sua máquina local.

b. Baixe o arquivo de vídeo de teste para dentro da pasta do projeto. O servidor está configurado para procurar por este arquivo específico. Use o comando abaixo no terminal:
   ```bash
   wget [https://jsoncompare.org/LearningContainer/SampleFiles/Video/MP4/Sample-MP4-Video-File-Download.mp4](https://jsoncompare.org/LearningContainer/SampleFiles/Video/MP4/Sample-MP4-Video-File-Download.mp4)
   ```
c. Após o passo anterior, sua pasta deve conter três arquivos: `server.py`, `client.py`, e `Sample-MP4-Video-File-Download.mp4`.

### 2. Execução
a. **No terminal do Servidor**, inicie o script:
   ```bash
   python3 server.py
   ```
   O servidor ficará ativo, aguardando conexões nas portas 65432 (TCP) e 65433 (UDP).

b. **No terminal do Cliente**, inicie o script:
   ```bash
   python3 client.py
   ```
   O cliente apresentará um menu para escolher entre TCP e UDP.

   **Nota:** Para testes em **máquinas diferentes**, edite o arquivo `client.py` e altere a variável `SERVER_HOST` de `'127.0.0.1'` para o endereço IP da máquina onde o servidor está rodando.

## Justificativa do Tamanho do Buffer

Foi escolhido um tamanho de buffer de **4096 bytes (4 KB)**. Esta é uma decisão de equilíbrio padrão em programação de redes pelas seguintes razões:
- **Eficiência de Memória:** Alinha-se ao tamanho da página de memória da maioria dos sistemas operacionais, otimizando operações de I/O.
- **Redução de Overhead:** Diminui drasticamente o número de chamadas de sistema (`send`/`recv`) em comparação com buffers menores, melhorando o desempenho.
- **Gerenciamento de Pacotes:** O sistema operacional gerencia de forma eficiente a fragmentação do buffer em múltiplos pacotes IP, mantendo um bom fluxo de dados sem sobrecarregar a rede.

## Resultados e Análise

Os testes foram realizados em `localhost` (`127.0.0.1`) para medir o desempenho em um ambiente de rede ideal, com latência mínima. Foram conduzidos três testes distintos para uma análise completa.

| Protocolo / Implementação | Tamanho do Buffer | Tamanho do Arquivo | Tempo de Transferência (s) | Observações |
| :---: | :---: | :---: | :---: | :--- |
| **TCP** | 4096 bytes | ~47.9 MB | **0.1887** | **SUCESSO:** Confiável e rápido, com controle de fluxo nativo. |
| **UDP (sem controle de fluxo)** | 4096 bytes | ~47.9 MB | **0.0897** | **FALHA:** Transferência corrompida. O arquivo não foi 100% entregue devido à desordem de pacotes. |
| **UDP (com controle de fluxo)**| 4096 bytes | ~47.9 MB | **6.7974** | **SUCESSO:** Funcional, porém lento devido à pausa manual para garantir a entrega. |

### Análise dos Resultados

A análise dos resultados revela a complexa relação entre velocidade, confiabilidade e a camada de implementação (protocolo vs. aplicação).

A primeira tentativa com **UDP (sem controle de fluxo)** registrou o tempo mais rápido de todos (`0.0897s`). No entanto, este teste resultou em **falha crítica**, pois o arquivo foi entregue de forma incompleta e corrompida. Isso ocorreu porque o servidor enviou pacotes em uma taxa superior à que o cliente conseguia processar. A natureza não confiável e sem garantia de ordem do UDP fez com que o pacote de "Fim de Arquivo" chegasse ao cliente prematuramente, encerrando a transferência com apenas uma fração dos dados recebidos. Este resultado prático demonstra que o UDP "puro" é inadequado para tarefas que exigem integridade de dados.

Para tornar a transferência UDP funcional, foi necessário implementar um **controle de fluxo na camada de aplicação** (uma pausa manual no servidor). Esta versão completou a tarefa com sucesso, mas com um tempo significativamente maior (`6.7974s`), pois o controle artificial impôs um grande *overhead* que subutilizou a capacidade da rede.

O **TCP**, em contrapartida, obteve um tempo excelente (`0.1887s`) e garantiu a entrega completa do arquivo sem necessitar de lógica adicional na aplicação. Seus mecanismos nativos e otimizados de controle de fluxo e confiabilidade se mostraram vastamente superiores a uma implementação manual simples sobre UDP.

## Conclusão

O projeto demonstra que a "velocidade" de um protocolo não pode ser analisada isoladamente de sua "confiabilidade". Para uma aplicação funcional de transferência de arquivos, a solução TCP foi superior tanto em desempenho quanto em simplicidade de implementação. O UDP, embora teoricamente mais leve, exigiu lógica adicional na aplicação para se tornar funcional, o que, no fim, comprometeu severamente seu desempenho na tarefa proposta.