const askBtn = document.getElementById("askBtn");
const queryInput = document.getElementById("query");
const responseDiv = document.getElementById("response");

askBtn.addEventListener("click", async () => {
    const query = queryInput.value.trim();
    if (!query) return alert("Digite uma pergunta!");

    responseDiv.textContent = "Carregando...";

    try {
        const res = await fetch("http://127.0.0.1:8001/ask", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question: query })
        });

        if (!res.ok) throw new Error("Erro ao consultar backend");

        const data = await res.json();
        responseDiv.textContent = data.answer || "Sem resposta do backend.";
    } catch (err) {
        console.error(err);
        responseDiv.textContent = "Ocorreu um erro ao buscar a resposta.";
    }
});
