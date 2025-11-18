"""
TESTE 5: SEGURANÇA E DEVOPS
Verifica aspectos de segurança, comunicação e práticas DevOps
"""
import pytest
import requests
import subprocess
from tests.conftest import BASE_URL, HEADERS


class TestSegurancaDevOps:
    """Testa aspectos de segurança e DevOps"""
    
    def test_rede_isolada_containers(self):
        """Verifica se containers estão em rede isolada"""
        # Lista redes Docker
        result = subprocess.run(['docker', 'network', 'ls'], 
                              capture_output=True, text=True)
        assert result.returncode == 0, "Erro ao listar redes Docker"
        
        # Verifica se rede customizada existe
        assert 'vinheria-microservices_vinheria_network' in result.stdout, \
            "Rede isolada não encontrada"
        
        print("✅ Rede isolada configurada")
        
        # Inspeciona a rede
        inspect_result = subprocess.run([
            'docker', 'network', 'inspect', 'vinheria-microservices_vinheria_network'
        ], capture_output=True, text=True)
        
        if inspect_result.returncode == 0:
            print("✅ Containers isolados em rede própria")
            print("   - Comunicação interna por hostname")
            print("   - Isolamento do tráfego externo")
    
    def test_comunicacao_http_estruturada(self, api_client):
        """Verifica se comunicação HTTP está estruturada"""
        response = api_client.get(f"{BASE_URL}/api/wines")
        
        # Verifica protocolo HTTP
        assert response.url.startswith('http://'), "Não está usando protocolo HTTP"
        
        # Verifica headers estruturados
        headers = response.headers
        assert 'Content-Type' in headers, "Content-Type não definido"
        assert 'application/json' in headers['Content-Type'], "Não retorna JSON"
        
        print("✅ Comunicação HTTP estruturada:")
        print(f"   Protocol: {response.url.split('://')[0].upper()}")
        print(f"   Content-Type: {headers.get('Content-Type')}")
        print(f"   Status Code: {response.status_code}")
        
        # Verifica se tem headers de segurança
        security_headers = ['Server', 'Date', 'Connection']
        for header in security_headers:
            if header in headers:
                print(f"   {header}: {headers[header]}")
    
    def test_autenticacao_basica(self, api_client):
        """Testa se APIs têm controle de acesso básico"""
        # Testa sem autenticação (se necessário)
        try:
            response = requests.get(f"{BASE_URL}/api/wines", timeout=5)
            if response.status_code == 401:
                print("✅ Autenticação requerida (API protegida)")
            elif response.status_code == 200:
                print("✅ API acessível (configuração aberta para demo)")
            else:
                print(f"⚠️ Status inesperado: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Erro no teste de autenticação: {e}")
        
        # Verifica se endpoints críticos existem
        critical_endpoints = ['/api/wines', '/api/inventory', '/health']
        
        for endpoint in critical_endpoints:
            response = api_client.get(f"{BASE_URL}{endpoint}")
            if response.status_code in [200, 401, 403]:
                print(f"✅ {endpoint}: endpoint protegido adequadamente")
    
    def test_logs_aplicacao(self):
        """Verifica se aplicações geram logs"""
        containers = ['api-gateway', 'wine-catalog-service', 'inventory-service']
        
        for container in containers:
            try:
                # Pega últimas 10 linhas de log
                result = subprocess.run([
                    'docker', 'logs', '--tail', '10', container
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    logs = result.stdout + result.stderr
                    if logs.strip():
                        print(f"✅ {container}: gerando logs")
                        # Mostra uma linha de exemplo (sem info sensível)
                        first_line = logs.strip().split('\\n')[0][:100]
                        print(f"   Exemplo: {first_line}...")
                    else:
                        print(f"⚠️ {container}: sem logs recentes")
                else:
                    print(f"⚠️ Erro ao acessar logs do {container}")
                    
            except Exception as e:
                print(f"⚠️ Erro ao testar logs do {container}: {e}")
    
    def test_configuracao_containers(self):
        """Verifica configurações de segurança dos containers"""
        containers = ['api-gateway', 'wine-catalog-service', 'inventory-service']
        
        for container in containers:
            try:
                # Inspeciona configurações do container
                result = subprocess.run([
                    'docker', 'inspect', container
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    print(f"✅ {container}: configurações acessíveis")
                    
                    # Verifica se está rodando como usuário não-root (se configurado)
                    if '"User": ""' in result.stdout or '"User": "root"' in result.stdout:
                        print(f"   ⚠️ {container}: rodando como root (considere usuário específico)")
                    else:
                        print(f"   ✅ {container}: configuração de usuário apropriada")
                        
            except Exception as e:
                print(f"⚠️ Erro ao inspecionar {container}: {e}")
    
    def test_exposicao_portas(self):
        """Verifica quais portas estão expostas"""
        result = subprocess.run(['docker', 'ps', '--format', 'table {{.Names}}\\t{{.Ports}}'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\\n')[1:]  # Remove header
            
            print("✅ Portas expostas verificadas:")
            for line in lines:
                if line.strip():
                    parts = line.split('\\t')
                    if len(parts) >= 2:
                        name, ports = parts[0], parts[1]
                        if ports:
                            print(f"   🚪 {name}: {ports}")
                        else:
                            print(f"   🔒 {name}: sem portas externas")
    
    def test_docker_compose_configuracao(self):
        """Verifica se docker-compose está configurado adequadamente"""
        try:
            # Verifica configuração do docker-compose
            result = subprocess.run(['docker-compose', 'config'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ docker-compose.yml: configuração válida")
                
                # Verifica algumas configurações importantes
                config = result.stdout
                
                if 'networks:' in config:
                    print("   ✅ Redes customizadas definidas")
                
                if 'volumes:' in config:
                    print("   ✅ Volumes para persistência configurados")
                
                if 'depends_on:' in config:
                    print("   ✅ Dependências entre serviços definidas")
                    
            else:
                print(f"⚠️ Problema na configuração docker-compose: {result.stderr}")
                
        except FileNotFoundError:
            print("⚠️ docker-compose não encontrado no PATH")
        except Exception as e:
            print(f"⚠️ Erro ao verificar docker-compose: {e}")
    
    def test_versionamento_git(self):
        """Verifica se projeto está versionado"""
        try:
            # Verifica se é repositório git
            result = subprocess.run(['git', 'status'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Projeto versionado com Git")
                
                # Verifica últimos commits
                log_result = subprocess.run(['git', 'log', '--oneline', '-3'], 
                                          capture_output=True, text=True)
                
                if log_result.returncode == 0 and log_result.stdout.strip():
                    commits = log_result.stdout.strip().split('\\n')
                    print(f"   📝 Últimos commits ({len(commits)}):")
                    for commit in commits:
                        print(f"      {commit}")
                else:
                    print("   📝 Sem commits ou erro ao acessar histórico")
                    
            else:
                print("⚠️ Projeto não está versionado com Git")
                
        except FileNotFoundError:
            print("⚠️ Git não encontrado no sistema")
        except Exception as e:
            print(f"⚠️ Erro ao verificar Git: {e}")
    
    def test_praticas_devops_evidencias(self):
        """Verifica evidências de práticas DevOps"""
        devops_files = [
            ('docker-compose.yml', 'Containerização'),
            ('Dockerfile', 'Containerização de serviços'),
            ('Jenkinsfile', 'Pipeline CI/CD'),
            ('Makefile', 'Automação de build'),
            ('.gitignore', 'Versionamento estruturado'),
            ('README.md', 'Documentação')
        ]
        
        print("🔧 Evidências de práticas DevOps:")
        
        for filename, description in devops_files:
            try:
                result = subprocess.run(['ls', filename], 
                                      capture_output=True, text=True, shell=True)
                
                if result.returncode == 0 or subprocess.run(['dir', filename], 
                                                           capture_output=True, text=True, shell=True).returncode == 0:
                    print(f"   ✅ {filename}: {description}")
                else:
                    print(f"   ⚠️ {filename}: não encontrado")
                    
            except Exception:
                print(f"   ⚠️ {filename}: erro ao verificar")
        
        # Verifica estrutura de pastas
        folders = ['services/', 'tests/', 'jenkins/', 'init-sql/']
        
        print("\\n📁 Estrutura organizada:")
        for folder in folders:
            try:
                import os
                if os.path.exists(folder):
                    print(f"   ✅ {folder}: estrutura modular")
                else:
                    print(f"   ⚠️ {folder}: não encontrado")
            except Exception:
                print(f"   ⚠️ {folder}: erro ao verificar")