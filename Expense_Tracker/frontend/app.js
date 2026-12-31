const API_BASE = "http://localhost:8000";

// ── DOM References ─────────────────────────────────────────────
const expenseForm = document.getElementById("expense-form");
const filterCategory = document.getElementById("filter-category");
const expenseTbody = document.getElementById("expense-tbody");
const totalSpendEl = document.getElementById("total-spend");
const totalCountEl = document.getElementById("total-count");

// ── Helper: Format currency ────────────────────────────────────
function formatCurrency(amount) {
    return "$" + Number(amount).toFixed(2);
}

// ── Helper: Get badge class for category ───────────────────────
function getBadgeClass(category) {
    const map = {
        Food: "badge-food",
        Travel: "badge-travel",
        Bills: "badge-bills",
        Shopping: "badge-shopping",
        Other: "badge-other",
    };
    return map[category] || "badge-other";
}

// ── Fetch & Render Expenses ────────────────────────────────────
async function loadExpenses() {
    const category = filterCategory.value;
    const url = category
        ? `${API_BASE}/expenses?category=${encodeURIComponent(category)}`
        : `${API_BASE}/expenses`;

    try {
        const res = await fetch(url);
        if (!res.ok) throw new Error("Failed to fetch expenses");
        const expenses = await res.json();
        renderTable(expenses);
    } catch (err) {
        console.error(err);
        expenseTbody.innerHTML =
            '<tr class="empty-row"><td colspan="5">Error loading expenses. Is the backend running?</td></tr>';
    }
}

// ── Fetch & Render Summary ─────────────────────────────────────
async function loadSummary() {
    try {
        const res = await fetch(`${API_BASE}/expenses/summary`);
        if (!res.ok) throw new Error("Failed to fetch summary");
        const summary = await res.json();
        totalSpendEl.textContent = formatCurrency(summary.total_spend);
        totalCountEl.textContent = summary.total_count;
    } catch (err) {
        console.error(err);
    }
}

// ── Render Table Rows ──────────────────────────────────────────
function renderTable(expenses) {
    if (!expenses || expenses.length === 0) {
        expenseTbody.innerHTML =
            '<tr class="empty-row"><td colspan="5">No expenses found.</td></tr>';
        return;
    }

    expenseTbody.innerHTML = expenses
        .map(
            (exp) => `
        <tr>
            <td>${exp.expense_date}</td>
            <td>${escapeHtml(exp.title)}</td>
            <td><span class="badge ${getBadgeClass(exp.category)}">${exp.category}</span></td>
            <td>${formatCurrency(exp.amount)}</td>
            <td><button class="btn btn-danger" onclick="deleteExpense(${exp.id})">Delete</button></td>
        </tr>
    `
        )
        .join("");
}

// ── Escape HTML to prevent XSS ─────────────────────────────────
function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
}

// ── Delete Expense ─────────────────────────────────────────────
async function deleteExpense(id) {
    if (!confirm("Are you sure you want to delete this expense?")) return;

    try {
        const res = await fetch(`${API_BASE}/expenses/${id}`, {
            method: "DELETE",
        });
        if (res.status === 404) {
            alert("Expense not found.");
            return;
        }
        if (!res.ok) throw new Error("Failed to delete expense");
        loadExpenses();
        loadSummary();
    } catch (err) {
        console.error(err);
        alert("Error deleting expense.");
    }
}

// ── Handle Form Submission ─────────────────────────────────────
expenseForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const payload = {
        title: document.getElementById("title").value.trim(),
        amount: parseFloat(document.getElementById("amount").value),
        category: document.getElementById("category").value,
        expense_date: document.getElementById("expense_date").value,
    };

    if (!payload.title || isNaN(payload.amount) || payload.amount <= 0) {
        alert("Please fill in all fields with valid values.");
        return;
    }

    try {
        const res = await fetch(`${API_BASE}/expenses`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            alert(err.detail || "Failed to add expense.");
            return;
        }

        // Reset form
        expenseForm.reset();
        // Set date to today by default
        document.getElementById("expense_date").value = new Date().toISOString().split("T")[0];

        loadExpenses();
        loadSummary();
    } catch (err) {
        console.error(err);
        alert("Error adding expense. Is the backend running?");
    }
});

// ── Filter Change ──────────────────────────────────────────────
filterCategory.addEventListener("change", loadExpenses);

// ── Initialize ─────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
    // Set default date to today
    document.getElementById("expense_date").value = new Date().toISOString().split("T")[0];
    loadExpenses();
    loadSummary();
});
