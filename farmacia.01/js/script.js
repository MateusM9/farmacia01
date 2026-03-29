// Funções utilitárias
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <i class="fas ${type === 'success' ? 'fa-check-circle' : 
                         type === 'error' ? 'fa-exclamation-circle' : 
                         'fa-exclamation-triangle'}"></i>
        <span>${message}</span>
    `;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

// Formatação de moeda
function formatMoney(value) {
    return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL'
    }).format(value);
}

// Formatação de data
function formatDate(dateString) {
    const date = new Date(dateString + 'T00:00:00');
    return date.toLocaleDateString('pt-BR');
}

// Validação de formulários
function validateForm(formId) {
    const form = document.getElementById(formId);
    const inputs = form.querySelectorAll('input[required]');
    
    for (let input of inputs) {
        if (!input.value.trim()) {
            showToast('Preencha todos os campos obrigatórios!', 'warning');
            input.focus();
            return false;
        }
    }
    
    return true;
}

// Confirmação de ação
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// Atualização automática de alertas
function atualizarAlertas() {
    fetch('/api/alertas')
        .then(response => response.json())
        .then(data => {
            const alertasContainer = document.getElementById('alertas-container');
            if (alertasContainer) {
                // Atualizar alertas
            }
        })
        .catch(error => console.error('Erro:', error));
}

// Atualizar a cada 5 minutos
setInterval(atualizarAlertas, 300000);

// Máscaras para inputs
document.addEventListener('DOMContentLoaded', function() {
    // Máscara para data
    const dateInputs = document.querySelectorAll('input[type="date"]');
    dateInputs.forEach(input => {
        input.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\D/g, '');
            if (value.length > 8) value = value.slice(0, 8);
            
            if (value.length > 4) {
                value = value.slice(0, 4) + '-' + value.slice(4);
            }
            if (value.length > 7) {
                value = value.slice(0, 7) + '-' + value.slice(7);
            }
            
            e.target.value = value;
        });
    });
    
    // Máscara para preço
    const priceInputs = document.querySelectorAll('.price-input');
    priceInputs.forEach(input => {
        input.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\D/g, '');
            value = (parseInt(value) / 100).toFixed(2);
            e.target.value = 'R$ ' + value.replace('.', ',');
        });
    });
    
    // Botões de ação
    document.querySelectorAll('.btn-delete').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const id = this.dataset.id;
            confirmAction('Tem certeza que deseja excluir?', () => {
                window.location.href = `/excluir/${id}`;
            });
        });
    });
});

// Busca em tempo real
let searchTimeout;
function buscarMedicamentos(query) {
    clearTimeout(searchTimeout);
    
    searchTimeout = setTimeout(() => {
        fetch(`/api/medicamentos/busca?q=${encodeURIComponent(query)}`)
            .then(response => response.json())
            .then(data => {
                const tbody = document.querySelector('#medicamentos-table tbody');
                if (tbody) {
                    tbody.innerHTML = '';
                    data.forEach(med => {
                        const row = document.createElement('tr');
                        row.innerHTML = `
                            <td>${med.nome}</td>
                            <td>${med.fabricante}</td>
                            <td>${med.quantidade}</td>
                            <td><span class="status-badge ${med.status}">${med.status}</span></td>
                            <td>
                                <button onclick="editar(${med.id})" class="btn-icon">
                                    <i class="fas fa-edit"></i>
                                </button>
                                <button onclick="movimentar(${med.id})" class="btn-icon">
                                    <i class="fas fa-exchange-alt"></i>
                                </button>
                            </td>
                        `;
                        tbody.appendChild(row);
                    });
                }
            });
    }, 300);
}

// Gráficos do Dashboard
function carregarGraficos() {
    fetch('/api/dashboard/dados')
        .then(response => response.json())
        .then(data => {
            // Gráfico de categorias
            const ctx1 = document.getElementById('chart-categorias');
            if (ctx1) {
                new Chart(ctx1, {
                    type: 'doughnut',
                    data: {
                        labels: data.categorias.map(c => c.nome),
                        datasets: [{
                            data: data.categorias.map(c => c.total),
                            backgroundColor: [
                                '#2c7da0',
                                '#61a5c2',
                                '#2a9d8f',
                                '#e9c46a',
                                '#e76f51',
                                '#6c757d'
                            ]
                        }]
                    }
                });
            }
            
            // Gráfico de movimentos
            const ctx2 = document.getElementById('chart-movimentos');
            if (ctx2) {
                new Chart(ctx2, {
                    type: 'line',
                    data: {
                        labels: data.movimentos.map(m => m.mes),
                        datasets: [
                            {
                                label: 'Entradas',
                                data: data.movimentos.map(m => m.entradas),
                                borderColor: '#2a9d8f',
                                backgroundColor: 'rgba(42, 157, 143, 0.1)',
                                tension: 0.4
                            },
                            {
                                label: 'Saídas',
                                data: data.movimentos.map(m => m.saidas),
                                borderColor: '#e76f51',
                                backgroundColor: 'rgba(231, 111, 81, 0.1)',
                                tension: 0.4
                            }
                        ]
                    }
                });
            }
        });
}

// Movimentação rápida
function movimentar(id) {
    const modal = document.getElementById('modal-movimentacao');
    if (modal) {
        modal.style.display = 'block';
        document.getElementById('medicamento-id').value = id;
    }
}

function registrarMovimentacao() {
    const form = document.getElementById('form-movimentacao');
    const formData = new FormData(form);
    
    fetch('/movimentacoes', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.sucesso) {
            showToast('Movimentação registrada com sucesso!');
            document.getElementById('modal-movimentacao').style.display = 'none';
            location.reload();
        } else {
            showToast(data.erro, 'error');
        }
    })
    .catch(error => {
        showToast('Erro ao registrar movimentação', 'error');
    });
}

// Exportar para Excel
function exportarExcel() {
    const tabela = document.querySelector('.table');
    if (!tabela) return;
    
    const wb = XLSX.utils.table_to_book(tabela, {sheet: "Sheet1"});
    XLSX.writeFile(wb, "medicamentos.xlsx");
}

// Exportar para PDF
function exportarPDF() {
    const element = document.querySelector('.table-container');
    if (!element) return;
    
    const opt = {
        margin: 1,
        filename: 'medicamentos.pdf',
        image: { type: 'jpeg', quality: 0.98 },
        html2canvas: { scale: 2 },
        jsPDF: { unit: 'in', format: 'a4', orientation: 'landscape' }
    };
    
    html2pdf().set(opt).from(element).save();
}