# API de Gestão Operacional Interna

Uma API FastAPI profissional e escalável para gestão operacional interna de empresas, com foco em controlo de acessos, auditoria e rastreabilidade.

## 📋 Descrição Funcional

Esta API é um backoffice interno de gestão operacional para empresas, com foco em controlo de acessos, auditoria e rastreabilidade. O seu propósito principal é permitir gerir utilizadores internos, recursos técnicos (como sistemas, serviços, servidores ou aplicações), e as permissões de acesso entre utilizadores e recursos, garantindo que todas as ações relevantes ficam registadas de forma auditável.

### Funcionalidades Principais

- **Gestão de Utilizadores**: Criar, atualizar, listar e remover utilizadores internos
- **Gestão de Recursos**: Gerir sistemas, serviços, servidores e aplicações
- **Controlo de Acessos**: Conceder e revogar acessos de forma explícita e controlada
- **Auditoria Completa**: Registo detalhado de todas as ações para efeitos de auditoria interna
- **Rate Limiting**: Proteção contra abuso com limites configuráveis
- **Logging Estruturado**: Logs consistentes para integração com sistemas externos

## 🏗️ Estrutura do Projeto

```
gestordeativosapi/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── __init__.py          # Agregador de rotas v1
│   │       ├── users.py             # Rotas de gestão de utilizadores
│   │       ├── resources.py         # Rotas de gestão de recursos
│   │       ├── accesses.py          # Rotas de gestão de acessos
│   │       └── audit.py             # Rotas de auditoria
│   ├── core/
│   │   ├── config.py                # Configuração com Pydantic
│   │   ├── logging.py               # Sistema de logging estruturado
│   │   └── security.py              # Autenticação API Key Bearer
│   ├── middleware/
│   │   └── rate_limit.py            # Middleware de rate limiting
│   ├── models/
│   │   ├── base.py                  # Modelos base e enums
│   │   ├── user.py                  # Modelos de utilizador
│   │   ├── resource.py              # Modelos de recurso
│   │   ├── access.py                # Modelos de acesso
│   │   └── audit.py                 # Modelos de auditoria
│   ├── services/
│   │   ├── database.py              # Camada de dados (in-memory)
│   │   ├── user_service.py          # Lógica de negócio de utilizadores
│   │   ├── resource_service.py      # Lógica de negócio de recursos
│   │   ├── access_service.py        # Lógica de negócio de acessos
│   │   └── audit_service.py         # Lógica de negócio de auditoria
│   ├── utils/                       # Utilitários (futuro)
│   └── main.py                      # Ponto de entrada da aplicação
├── tests/                           # Testes (futuro)
├── requirements.txt                 # Dependências Python
├── Dockerfile                       # Configuração Docker
├── docker-compose.yml               # Orquestração Docker
├── .env.example                     # Exemplo de configuração
└── README.md                        # Documentação
```

## ⚙️ Configuração do Ambiente

### 1. Clonar o Repositório

```bash
git clone <repositorio>
cd gestordeativosapi
```

### 2. Criar Ambiente Virtual

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar Variáveis de Ambiente

Copie o ficheiro `.env.example` para `.env` e configure as variáveis:

```bash
cp .env.example .env
```

Edite o ficheiro `.env` com as suas configurações específicas.

## 🚀 Como Arrancar a Aplicação

### Localmente

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Via Docker

```bash
# Construir e arrancar com docker-compose
docker-compose up --build

# Ou apenas arrancar se já construído
docker-compose up
```

### Verificar Funcionamento

A API estará disponível em:
- **API**: `http://localhost:8000`
- **Documentação Swagger**: `http://localhost:8000/docs`
- **Documentação ReDoc**: `http://localhost:8000/redoc`
- **Health Check**: `http://localhost:8000/health`

## 🔐 Sistema de Autenticação

### API Key Bearer

A API utiliza autenticação por API Key com esquema Bearer. No entanto, para melhor experiência de utilização, o sistema aceita ambos os formatos:

1. **Formato Padrão Bearer**: `Authorization: Bearer sua-api-key`
2. **Formato Simplificado**: `Authorization: sua-api-key`

### Como Usar no Swagger

1. Clique no botão **"Authorize"** no topo da documentação Swagger
2. No campo de texto, insira apenas a sua API key (sem "Bearer ")
3. Clique em **"Authorize"**
4. O sistema adicionará automaticamente o prefixo "Bearer " quando necessário

### Configuração das API Keys

No ficheiro `.env`, configure as chaves válidas:

```env
API_KEYS=key1,key2,key3
API_KEY_NAME=X-API-Key
```

## 🚦 Rate Limiting

O sistema inclui rate limiting configurável através de variáveis de ambiente:

```env
RATE_LIMIT_REQUESTS=100    # Número máximo de requisições
RATE_LIMIT_WINDOW=60       # Janela temporal em segundos
```

### Headers de Rate Limit

Cada resposta inclui headers informativos:
- `X-RateLimit-Limit`: Limite de requisições
- `X-RateLimit-Window`: Janela temporal
- `X-RateLimit-Reset`: Tempo até reset do limite
- `Retry-After`: Tempo de espera (quando limitado)

## 📊 Versionamento da API

A API suporta versionamento configurável através do ficheiro `.env`:

```env
API_VERSION=v1
```

As rotas seguem o padrão: `/api/{version}/endpoint`

Exemplo: `/api/v1/users`

### Benefícios do Versionamento

- Coexistência de múltiplas versões
- Migração gradual entre versões
- Manutenção de backward compatibility
- Documentação separada por versão

## 🌐 Configuração CORS

O CORS é configurável através de variáveis de ambiente:

```env
CORS_ORIGINS=http://localhost:3000,https://seu-dominio.com
CORS_METHODS=GET,POST,PUT,DELETE
CORS_HEADERS=Content-Type,Authorization
```

## 📝 Logging Estruturado

O sistema utiliza logging estruturado configurável:

```env
LOG_LEVEL=INFO          # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT=json         # json ou text
```

### Formatos de Log

**JSON Format** (recomendado para produção):
```json
{
  "timestamp": "2025-01-02T10:30:00Z",
  "level": "INFO",
  "logger": "app.services.user_service",
  "message": "User created successfully",
  "module": "user_service",
  "function": "create_user",
  "line": 45,
  "user_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

**Text Format** (útil para desenvolvimento):
```
[2025-01-02T10:30:00Z] INFO app.services.user_service:create_user:45 - User created successfully
```

## 🔧 Configuração da Porta

A porta da API é configurável através do ficheiro `.env`:

```env
API_PORT=8000
```

### Porta no Docker

No `docker-compose.yml`, a porta também é configurável:

```yaml
ports:
  - "${API_PORT:-8000}:${API_PORT:-8000}"
```

## 📚 Exemplos de Utilização

### Criar Utilizador

```bash
curl -X POST "http://localhost:8000/api/v1/users/" \
  -H "Authorization: sua-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "joao.silva",
    "email": "joao.silva@empresa.com",
    "full_name": "João Silva",
    "department": "TI",
    "role": "Administrador",
    "is_active": true
  }'
```

### Criar Recurso

```bash
curl -X POST "http://localhost:8000/api/v1/resources/" \
  -H "Authorization: sua-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Servidor Web Principal",
    "description": "Servidor principal de aplicações web",
    "resource_type": "SERVER",
    "location": "Data Center 1",
    "owner": "equipe.infra@empresa.com",
    "is_active": true
  }'
```

### Conceder Acesso

```bash
curl -X POST "http://localhost:8000/api/v1/accesses/" \
  -H "Authorization: sua-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-id-here",
    "resource_id": "resource-id-here",
    "access_level": "ADMIN",
    "reason": "Acesso administrativo necessário",
    "expires_at": "2025-12-31T23:59:59Z"
  }'
```

### Consultar Auditoria

```bash
curl -X GET "http://localhost:8000/api/v1/audit/?user_id=user-id-here&page=1&size=10" \
  -H "Authorization: sua-api-key"
```

## 🧪 Testes

Para executar os testes (quando implementados):

```bash
# Executar todos os testes
pytest

# Executar com coverage
pytest --cov=app

# Executar testes específicos
pytest tests/test_users.py
```

## 🚀 Deploy em Produção

### Considerações de Segurança

1. **Variáveis de Ambiente**: Nunca exponha `.env` em produção
2. **API Keys**: Use chaves fortes e únicas
3. **HTTPS**: Sempre use HTTPS em produção
4. **Rate Limiting**: Configure limites apropriados
5. **Logging**: Use formato JSON para integração com sistemas centralizados

### Performance

1. **Database**: Considere PostgreSQL ou MySQL para produção
2. **Redis**: Use Redis para rate limiting distribuído
3. **Load Balancer**: Configure load balancing para alta disponibilidade
4. **Monitoring**: Integre com sistemas de monitorização

### Docker Production

```bash
# Build para produção
docker build -t gestordeativosapi:prod .

# Run com configurações de produção
docker run -d \
  --name gestordeativosapi-prod \
  --env-file .env.prod \
  -p 8000:8000 \
  gestordeativosapi:prod
```

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para a feature (`git checkout -b feature/nova-feature`)
3. Commit as mudanças (`git commit -am 'Adiciona nova feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está licenciado sob a Licença MIT - veja o ficheiro [LICENSE](LICENSE) para detalhes.

## 🆘 Suporte

Para suporte ou dúvidas:
- Abra uma issue no GitHub
- Contacte a equipa de desenvolvimento
- Consulte a documentação em `/docs`

---

**Nota**: Esta API foi desenhada para uso interno e não deve ser exposta publicamente sem as devidas medidas de segurança.
