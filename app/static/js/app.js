const API_BASE = "/produtos";

const selectors = {
  productsBody: document.getElementById("products-body"),
  feedback: document.getElementById("feedback"),
  cacheIndicator: document.getElementById("cache-indicator"),
  createForm: document.getElementById("create-form"),
  updateForm: document.getElementById("update-form"),
  deleteBtn: document.getElementById("delete-btn"),
  refreshBtn: document.getElementById("refresh-btn"),
  exportBtn: document.getElementById("export-btn"),
  metrics: {
    totalProdutos: document.getElementById("metric-total-produtos"),
    totalCategorias: document.getElementById("metric-total-categorias"),
    valorMedio: document.getElementById("metric-valor-medio"),
    valorTotal: document.getElementById("metric-valor-total"),
    precoExtremos: document.getElementById("metric-preco-extremos"),
    topCategory: document.getElementById("metric-top-category"),
    topCategoryCount: document.getElementById("metric-top-category-count"),
    topCategoriesList: document.getElementById("top-categories-list"),
  },
  historyList: document.getElementById("history-list"),
};

const showFeedback = (message, type = "success") => {
  selectors.feedback.textContent = message;
  selectors.feedback.className = `feedback ${type}`;
};

const clearFeedback = () => {
  selectors.feedback.textContent = "";
  selectors.feedback.className = "feedback";
};

const serializeForm = (form) => {
  const data = {};
  new FormData(form).forEach((value, key) => {
    if (value === "") return;
    if (key === "preco") {
      data[key] = Number(value);
    } else if (key === "tags") {
      data[key] = value
        .split(",")
        .map((tag) => tag.trim())
        .filter(Boolean);
    } else {
      data[key] = value;
    }
  });
  return data;
};

const request = async (path, options = {}) => {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json")
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    const detail =
      typeof data === "object" ? JSON.stringify(data) : String(data);
    throw new Error(detail || "Erro inesperado");
  }
  return data;
};

const formatCurrency = (value = 0) =>
  Number(value).toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
    minimumFractionDigits: 2,
  });

const formatDateTime = (value) =>
  value ? new Date(value).toLocaleString("pt-BR") : "-";

const renderProducts = (produtos = []) => {
  if (!produtos.length) {
    selectors.productsBody.innerHTML =
      '<tr><td colspan="5" style="text-align:center;padding:1rem">Nenhum produto ainda.</td></tr>';
    return;
  }

  selectors.productsBody.innerHTML = produtos
    .map(
      (item) => `
      <tr>
        <td><code>${item.id}</code></td>
        <td>${item.nome ?? "-"}</td>
        <td>${item.categoria ?? "-"}</td>
        <td>R$ ${Number(item.preco || 0).toFixed(2)}</td>
        <td>${new Date().toLocaleString()}</td>
      </tr>
    `
    )
    .join("");
};

const fetchProducts = async () => {
  clearFeedback();
  selectors.cacheIndicator.hidden = true;

  try {
    const data = await request("/", { method: "GET" });
    renderProducts(data.dados || []);
    selectors.cacheIndicator.hidden = false;
    selectors.cacheIndicator.textContent = data.from_cache
      ? "Resposta via Redis"
      : "Consulta direta ao Mongo";
  } catch (error) {
    showFeedback(error.message, "error");
  }
};

const renderDashboard = (metrics = {}) => {
  const {
    total_produtos = 0,
    categorias_unicas = 0,
    valor_medio = 0,
    valor_total = 0,
    preco_minimo = 0,
    preco_maximo = 0,
    top_categorias = [],
  } = metrics;

  selectors.metrics.totalProdutos.textContent = total_produtos;
  selectors.metrics.totalCategorias.textContent = `Categorias únicas: ${categorias_unicas}`;
  selectors.metrics.valorMedio.textContent = formatCurrency(valor_medio);
  selectors.metrics.valorTotal.textContent = formatCurrency(valor_total);
  selectors.metrics.precoExtremos.textContent = `Min: ${formatCurrency(
    preco_minimo
  )} · Máx: ${formatCurrency(preco_maximo)}`;

  if (top_categorias.length) {
    selectors.metrics.topCategory.textContent = top_categorias[0].categoria;
    selectors.metrics.topCategoryCount.textContent = `${top_categorias[0].total} itens`;
    selectors.metrics.topCategoriesList.innerHTML = top_categorias
      .map(
        (item) =>
          `<li><strong>${item.categoria}</strong> — ${item.total} produto(s)</li>`
      )
      .join("");
  } else {
    selectors.metrics.topCategory.textContent = "—";
    selectors.metrics.topCategoryCount.textContent = "0 itens";
    selectors.metrics.topCategoriesList.innerHTML =
      "<li>Nenhuma categoria registrada.</li>";
  }
};

const fetchDashboard = async () => {
  try {
    const data = await request("/dashboard", { method: "GET" });
    renderDashboard(data);
  } catch (error) {
    console.error("Erro ao carregar dashboard:", error.message);
  }
};

const renderHistory = (entries = []) => {
  if (!entries.length) {
    selectors.historyList.innerHTML = `
      <li>
        <strong>Nenhum evento ainda</strong>
        <span>As criações, atualizações e exclusões aparecem aqui.</span>
      </li>`;
    return;
  }

  selectors.historyList.innerHTML = entries
    .map(
      (entry) => `
        <li>
          <strong>${entry.acao.toUpperCase()} • ${entry.dados?.nome ?? "Sem nome"}</strong>
          <span>${formatDateTime(entry.timestamp)} — ID ${entry.produto_id}</span>
        </li>
      `
    )
    .join("");
};

const fetchHistory = async () => {
  try {
    const data = await request("/historico?limit=20", { method: "GET" });
    renderHistory(data.dados || []);
  } catch (error) {
    console.error("Erro ao carregar histórico:", error.message);
  }
};

const refreshAll = () => {
  fetchProducts();
  fetchDashboard();
  fetchHistory();
};

const initCreateForm = () => {
  selectors.createForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      const payload = serializeForm(event.currentTarget);
      await request("/", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      event.currentTarget.reset();
      showFeedback("Produto cadastrado!", "success");
      refreshAll();
    } catch (error) {
      showFeedback(error.message, "error");
    }
  });
};

const initUpdateForm = () => {
  selectors.updateForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const payload = serializeForm(event.currentTarget);
    const productId = payload.id;
    delete payload.id;

    if (!productId) {
      showFeedback("Informe o ID do produto.", "error");
      return;
    }

    if (!Object.keys(payload).length) {
      showFeedback("Nada para atualizar.", "error");
      return;
    }

    try {
      await request(`/${productId}`, {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      showFeedback("Produto atualizado!", "success");
      refreshAll();
    } catch (error) {
      showFeedback(error.message, "error");
    }
  });

  selectors.deleteBtn.addEventListener("click", async () => {
    const productId = selectors.updateForm.elements["id"].value.trim();
    if (!productId) {
      showFeedback("Informe o ID antes de remover.", "error");
      return;
    }

    if (!confirm("Tem certeza que deseja remover este produto?")) return;

    try {
      await request(`/${productId}`, { method: "DELETE" });
      selectors.updateForm.reset();
      showFeedback("Produto removido!", "success");
      refreshAll();
    } catch (error) {
      showFeedback(error.message, "error");
    }
  });
};

const initRefreshButton = () => {
  selectors.refreshBtn.addEventListener("click", refreshAll);
};

const initExportButton = () => {
  selectors.exportBtn.addEventListener("click", async () => {
    try {
      showFeedback("Gerando arquivo Excel...", "success");
      
      const response = await fetch(`${API_BASE}/exportar`, {
        method: "POST",
      });

      // Verifica se a resposta é um erro
      const contentType = response.headers.get("content-type") || "";
      if (!response.ok) {
        let errorMessage = "Erro ao exportar dados";
        if (contentType.includes("application/json")) {
          const errorData = await response.json().catch(() => ({}));
          errorMessage = errorData.erro || errorMessage;
        } else {
          const text = await response.text().catch(() => "");
          errorMessage = text || errorMessage;
        }
        throw new Error(errorMessage);
      }

      // Verifica se é um arquivo Excel
      if (!contentType.includes("spreadsheet") && !contentType.includes("excel")) {
        // Pode ser que retornou JSON de erro
        const data = await response.json().catch(() => null);
        if (data && data.erro) {
          throw new Error(data.erro);
        }
        throw new Error("Resposta inesperada do servidor");
      }

      // Obtém o nome do arquivo do header Content-Disposition ou usa um padrão
      const contentDisposition = response.headers.get("Content-Disposition");
      let filename = "catalogo_produtos.xlsx";
      if (contentDisposition) {
        const filenameMatch = contentDisposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/);
        if (filenameMatch) {
          filename = filenameMatch[1].replace(/['"]/g, "");
        }
      }

      // Cria um blob e faz o download
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);

      showFeedback("Arquivo Excel baixado com sucesso!", "success");
    } catch (error) {
      console.error("Erro ao exportar:", error);
      showFeedback(error.message || "Erro ao exportar dados. Verifique se openpyxl está instalado.", "error");
    }
  });
};

const bootstrap = () => {
  initCreateForm();
  initUpdateForm();
  initRefreshButton();
  initExportButton();
  refreshAll();
};

document.addEventListener("DOMContentLoaded", bootstrap);

