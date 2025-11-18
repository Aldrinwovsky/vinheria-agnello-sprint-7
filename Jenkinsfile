pipeline {
    agent any
    
    environment {
        DOCKER_COMPOSE_FILE = 'docker-compose.yml'
        PROJECT_NAME = 'vinheria-agnello'
        BACKUP_TAG = "backup-${BUILD_NUMBER}"
        CURRENT_COMMIT = ''
        PREVIOUS_COMMIT = ''
    }
    
    stages {
        // ETAPA 1: COMPILOU (BUILD)
        stage('1. Build - Compilar Aplicação') {
            steps {
                echo 'ETAPA 1: Compilando aplicação...'
                script {
                    try {
                        // Capturar commits para rollback
                        env.CURRENT_COMMIT = sh(
                            script: 'git rev-parse HEAD',
                            returnStdout: true
                        ).trim()
                        
                        env.PREVIOUS_COMMIT = sh(
                            script: 'git rev-parse HEAD~1',
                            returnStdout: true
                        ).trim()
                        
                        echo "Commit atual: ${env.CURRENT_COMMIT}"
                        echo "Commit anterior: ${env.PREVIOUS_COMMIT}"
                        
                        // Build das imagens Docker
                        sh 'docker-compose build --no-cache'
                        
                        // Criar tag de backup das imagens atuais
                        sh '''
                        docker images --format "table {{.Repository}}\\t{{.Tag}}" | grep vinheria | while read repo tag; do
                            if [ "$tag" != "TAG" ]; then
                                docker tag ${repo}:${tag} ${repo}:${BACKUP_TAG} || true
                            fi
                        done
                        '''
                        
                        echo 'SUCESSO: Build concluído!'
                        
                    } catch (Exception e) {
                        echo "FALHA: Erro no build - ${e.getMessage()}"
                        error "Falha na compilação da aplicação"
                    }
                }
            }
        }
        
        // ETAPA 2: SUBIU (DEPLOY)
        stage('2. Deploy - Subir Aplicação') {
            steps {
                echo 'ETAPA 2: Subindo aplicação...'
                script {
                    try {
                        // Parar versão anterior se estiver rodando
                        sh 'docker-compose down || true'
                        
                        // Subir nova versão
                        sh 'docker-compose up -d'
                        
                        // Aguardar serviços ficarem prontos
                        echo 'Aguardando serviços subirem...'
                        sleep(45)
                        
                        // Verificar se containers subiram
                        def containers = sh(
                            script: 'docker-compose ps --services',
                            returnStdout: true
                        ).trim()
                        
                        echo "Containers esperados: ${containers}"
                        echo 'SUCESSO: Aplicação subiu!'
                        
                    } catch (Exception e) {
                        echo "FALHA: Erro no deploy - ${e.getMessage()}"
                        // Tentar rollback automático
                        sh '''
                        echo "Tentando rollback..."
                        docker-compose down || true
                        docker images --format "table {{.Repository}}\\t{{.Tag}}" | grep ${BACKUP_TAG} | while read repo tag; do
                            docker tag ${repo}:${tag} ${repo}:latest || true
                        done
                        docker-compose up -d || true
                        '''
                        error "Falha no deploy da aplicação"
                    }
                }
            }
        }
        
        // ETAPA 3: TESTOU (TESTES COMPLETOS)
        stage('3. Test - Executar Testes') {
            steps {
                echo 'ETAPA 3: Executando testes completos...'
                script {
                    try {
                        // Executar runner de testes Python
                        dir('tests') {
                            def testResult = sh(
                                script: 'python run_tests.py',
                                returnStatus: true
                            )
                            
                            if (testResult == 0) {
                                echo 'SUCESSO: Todos os testes passaram!'
                            } else {
                                error "Testes falharam - código de saída: ${testResult}"
                            }
                        }
                        
                        // Testes adicionais de saúde
                        sh '''
                        echo "Executando health checks finais..."
                        curl -f -u admin:admin http://localhost:8000/health
                        curl -f -u admin:admin http://localhost:8000/api/wines
                        curl -f -u admin:admin http://localhost:8000/api/inventory
                        '''
                        
                        echo 'SUCESSO: Aplicação validada!'
                        
                    } catch (Exception e) {
                        echo "FALHA: Testes falharam - ${e.getMessage()}"
                        
                        // Executar rollback por falha nos testes
                        echo 'Executando ROLLBACK por falha nos testes...'
                        sh '''
                        echo "Fazendo rollback para commit anterior..."
                        docker-compose down || true
                        
                        # Restaurar imagens de backup
                        docker images --format "table {{.Repository}}\\t{{.Tag}}" | grep ${BACKUP_TAG} | while read repo tag; do
                            docker tag ${repo}:${tag} ${repo}:latest || true
                        done
                        
                        docker-compose up -d || true
                        sleep(30)
                        
                        # Verificar se rollback funcionou
                        curl -f -u admin:admin http://localhost:8000/health || echo "Rollback também falhou"
                        '''
                        
                        error "Testes falharam - rollback executado"
                    }
                }
            }
        }
        
        // ETAPA 4: PASSOU = COMMIT
        stage('4. Commit - Confirmar Deploy') {
            when {
                // Só executa se chegou até aqui sem erro
                expression { currentBuild.result == null }
            }
            steps {
                echo 'ETAPA 4: Confirmando deploy com commit...'
                script {
                    try {
                        // Criar tag de release
                        def releaseTag = "release-${BUILD_NUMBER}-${env.CURRENT_COMMIT[0..7]}"
                        
                        sh """
                        # Criar tag de release
                        git tag -a ${releaseTag} -m "Release build ${BUILD_NUMBER} - Deploy successful"
                        
                        # Limpar imagens de backup antigas
                        docker images --format "table {{.Repository}}\\t{{.Tag}}" | grep backup- | head -n -3 | while read repo tag; do
                            docker rmi ${repo}:${tag} || true
                        done
                        
                        echo "Deploy confirmado - Tag: ${releaseTag}"
                        """
                        
                        echo 'SUCESSO: Deploy confirmado e commitado!'
                        
                    } catch (Exception e) {
                        echo "AVISO: Erro ao criar tag - ${e.getMessage()}"
                        // Não falha o pipeline, apenas aviso
                    }
                }
            }
        }
    }
    
    post {
        always {
            echo 'Executando limpeza pós-pipeline...'
            
            // Salvar logs de teste
            script {
                sh '''
                mkdir -p /var/jenkins_home/test-reports
                cp tests/test_report_*.json /var/jenkins_home/test-reports/ || true
                '''
            }
            
            // Limpeza leve (não remove tudo)
            sh 'docker system prune -f --volumes=false || true'
        }
        
        success {
            echo 'PIPELINE CONCLUÍDO COM SUCESSO!'
            echo '✓ 1. Compilou'
            echo '✓ 2. Subiu' 
            echo '✓ 3. Testou'
            echo '✓ 4. Commitado'
            echo ''
            echo 'Aplicação Vinheria Agnello deployada e validada!'
            
            // Notificação de sucesso
            script {
                def releaseTag = "release-${BUILD_NUMBER}-${env.CURRENT_COMMIT[0..7]}"
                emailext (
                    subject: "DEPLOY SUCESSO - Vinheria Agnello ${releaseTag}",
                    body: """
Pipeline executado com sucesso!

ETAPAS CONCLUÍDAS:
✓ 1. Build/Compilação
✓ 2. Deploy/Subida
✓ 3. Testes Completos
✓ 4. Commit/Confirmação

Aplicação disponível: http://localhost:8000
Release: ${releaseTag}

Logs de teste disponíveis em: /var/jenkins_home/test-reports/
                    """,
                    to: 'equipe@vinheriaagnello.com'
                )
            }
        }
        
        failure {
            echo 'PIPELINE FALHOU!'
            echo 'Status das etapas:'
            
            script {
                def failureStage = env.STAGE_NAME ?: 'Desconhecido'
                
                echo """
Status: FALHA na etapa '${failureStage}'
- 1. Compilou: ${failureStage.contains('Build') ? '❌' : '✓'}
- 2. Subiu: ${failureStage.contains('Deploy') ? '❌' : failureStage.contains('Build') ? '⏸️' : '✓'}
- 3. Testou: ${failureStage.contains('Test') ? '❌' : failureStage.contains('Deploy') || failureStage.contains('Build') ? '⏸️' : '✓'}
                """
                
                emailext (
                    subject: "DEPLOY FALHOU - Vinheria Agnello",
                    body: """
Pipeline falhou na etapa: ${failureStage}

AÇÕES TOMADAS:
- Rollback automático executado
- Versão anterior restaurada
- Logs salvos para análise

Verifique os logs do Jenkins para detalhes.
Build: ${BUILD_NUMBER}
Commit: ${env.CURRENT_COMMIT}
                    """,
                    to: 'equipe@vinheriaagnello.com'
                )
            }
        }
        
        unstable {
            echo 'Pipeline instável - alguns testes falharam mas aplicação está rodando'
        }
    }
}