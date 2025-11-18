#!/usr/bin/env python3
"""
EXECUTOR DE TESTES VINHERIA AGNELLO - FIAP
Executa todos os testes em ordem sequencial
"""
import os
import sys
import subprocess
import json
from datetime import datetime


class TestRunner:
    def __init__(self):
        self.test_results = []
        self.start_time = datetime.now()
        
    def run_command(self, command, description):
        """Executa comando e captura resultado"""
        print(f"\n{'='*60}")
        print(f"🔄 {description}")
        print(f"{'='*60}")
        
        try:
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True,
                timeout=300  # 5 minutos timeout
            )
            
            if result.returncode == 0:
                print(f"✅ SUCESSO: {description}")
                if result.stdout:
                    print(f"Output: {result.stdout[:500]}...")
                return True
            else:
                print(f"❌ FALHA: {description}")
                print(f"Erro: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print(f"⏱️ TIMEOUT: {description}")
            return False
        except Exception as e:
            print(f"🚨 ERRO: {description} - {str(e)}")
            return False
    
    def run_pytest(self, test_file, description):
        """Executa teste específico com pytest"""
        command = f"python -m pytest {test_file} -v --tb=short --no-header"
        return self.run_command(command, description)
    
    def generate_report(self):
        """Gera relatório final"""
        end_time = datetime.now()
        duration = end_time - self.start_time
        
        print(f"\n{'='*80}")
        print(f"📊 RELATÓRIO FINAL DE TESTES - VINHERIA AGNELLO")
        print(f"{'='*80}")
        print(f"🕒 Início: {self.start_time.strftime('%H:%M:%S')}")
        print(f"🏁 Fim: {end_time.strftime('%H:%M:%S')}")
        print(f"⏱️ Duração: {duration}")
        print(f"\n📋 Resultados:")
        
        passed = sum(1 for r in self.test_results if r['passed'])
        total = len(self.test_results)
        
        for i, result in enumerate(self.test_results, 1):
            status = "✅ PASSOU" if result['passed'] else "❌ FALHOU"
            print(f"  {i}. {result['name']}: {status}")
        
        print(f"\n📈 Resumo: {passed}/{total} testes passaram")
        
        if passed == total:
            print(f"🎉 TODOS OS TESTES PASSARAM!")
            return True
        else:
            print(f"🚨 {total - passed} TESTE(S) FALHARAM!")
            return False
    
    def run_all_tests(self):
        """Executa todos os testes em sequência"""
        print("🍷 VINHERIA AGNELLO - EXECUTOR DE TESTES AUTOMÁTICOS")
        print("🎯 FIAP - Arquitetura de Software")
        print(f"📅 {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        
        # Lista de testes na ordem correta
        tests = [
            {
                'file': 'test_1_infraestrutura.py',
                'name': 'Infraestrutura (DHCP/DNS)',
                'description': 'Verificando containers e rede'
            },
            {
                'file': 'test_2_microsservicos.py', 
                'name': 'Microsserviços',
                'description': 'Testando APIs e endpoints'
            },
            {
                'file': 'test_3_banco_dados.py',
                'name': 'Banco de Dados',
                'description': 'Validando conexões PostgreSQL'
            },
            {
                'file': 'test_4_comunicacao_rest.py',
                'name': 'Comunicação REST',
                'description': 'Testando integração entre serviços'
            },
            {
                'file': 'test_5_seguranca_devops.py',
                'name': 'Segurança e DevOps',
                'description': 'Validando autenticação e CI/CD'
            }
        ]
        
        # Executar testes sequencialmente
        all_passed = True
        for test in tests:
            passed = self.run_pytest(test['file'], test['description'])
            
            self.test_results.append({
                'name': test['name'],
                'file': test['file'],
                'passed': passed
            })
            
            if not passed:
                all_passed = False
                print(f"\n⚠️ TESTE FALHOU: {test['name']}")
                
                # Pergunta se deve continuar
                continue_tests = input("Continuar executando os próximos testes? (s/N): ").lower()
                if continue_tests not in ['s', 'sim', 'y', 'yes']:
                    print("🛑 Execução interrompida pelo usuário")
                    break
        
        # Gerar relatório final
        final_result = self.generate_report()
        
        # Salvar relatório em arquivo
        self.save_report_file()
        
        return final_result
    
    def save_report_file(self):
        """Salva relatório em arquivo JSON"""
        report_data = {
            'timestamp': self.start_time.isoformat(),
            'duration_seconds': (datetime.now() - self.start_time).total_seconds(),
            'results': self.test_results,
            'summary': {
                'total_tests': len(self.test_results),
                'passed': sum(1 for r in self.test_results if r['passed']),
                'failed': sum(1 for r in self.test_results if not r['passed'])
            }
        }
        
        report_file = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
            print(f"📄 Relatório salvo em: {report_file}")
        except Exception as e:
            print(f"⚠️ Erro ao salvar relatório: {e}")


if __name__ == "__main__":
    # Mudar para diretório dos testes
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    print("🚀 Iniciando execução dos testes...")
    
    runner = TestRunner()
    success = runner.run_all_tests()
    
    # Retornar código de saída apropriado
    sys.exit(0 if success else 1)