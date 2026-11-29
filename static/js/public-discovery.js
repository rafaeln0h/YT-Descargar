(() => {
    "use strict";
    const query = document.getElementById("musicDiscoveryQuery");
    const category = document.getElementById("musicDiscoveryCategory");
    const button = document.getElementById("musicDiscoverySearch");
    const status = document.getElementById("musicDiscoveryStatus");
    const results = document.getElementById("musicDiscoveryResults");
    if (!query || !category || !button || !status || !results) return;

    function renderItems(items) {
        results.replaceChildren();
        for (const item of items) {
            const row = document.createElement("div");
            row.className = "music-discovery-result";
            const link = document.createElement("button");
            link.type = "button";
            link.className = "music-discovery-choice";
            const title = document.createElement("strong");
            title.textContent = item.title || "Sin título";
            const detail = document.createElement("span");
            detail.textContent = [item.artist, item.year, item.type].filter(Boolean).join(" · ");
            link.append(title, detail);
            link.addEventListener("click", () => {
                const url = document.getElementById("urlInput");
                document.querySelector('[data-ymd-tab="download"]')?.click();
                url.value = item.url;
                url.dispatchEvent(new Event("input", { bubbles: true }));
                url.focus();
            });
            row.appendChild(link);
            if (item.type === "song" && item.url.includes("watch?v=")) {
                const radio = document.createElement("button");
                radio.type = "button";
                radio.className = "music-discovery-radio";
                radio.textContent = "Radio";
                radio.addEventListener("click", () => explore("radio", new URL(item.url).searchParams.get("v")));
                row.appendChild(radio);
            }
            results.appendChild(row);
        }
        status.textContent = items.length ? `${items.length} resultados. Elige uno para revisar su enlace.` : "No se encontraron resultados.";
    }

    async function search() {
        const term = query.value.trim();
        if (!term) { status.textContent = "Escribe qué quieres buscar."; return; }
        button.disabled = true;
        status.textContent = "Buscando…";
        results.replaceChildren();
        try {
            const params = new URLSearchParams({ q: term, category: category.value });
            const response = await fetch(`/api/discovery/music?${params}`);
            const payload = await response.json();
            if (!response.ok || payload.status !== "ok") throw new Error(payload.error || "La búsqueda no está disponible.");
            renderItems(payload.items);
        } catch (error) {
            status.textContent = error.message;
        } finally {
            button.disabled = false;
        }
    }
    button.addEventListener("click", search);
    query.addEventListener("keydown", (event) => {
        if (event.key === "Enter") { event.preventDefault(); search(); }
    });
    const suggestions = document.getElementById("musicDiscoverySuggestions");
    let suggestionTimer;
    query.addEventListener("input", () => {
        clearTimeout(suggestionTimer);
        const term = query.value.trim();
        if (!suggestions || term.length < 2) { suggestions?.replaceChildren(); return; }
        suggestionTimer = setTimeout(async () => {
            try {
                const response = await fetch(`/api/discovery/suggestions?${new URLSearchParams({ q: term })}`);
                if (!response.ok || query.value.trim() !== term) return;
                const payload = await response.json();
                suggestions.replaceChildren(...(payload.items || []).map((value) => {
                    const option = document.createElement("option");
                    option.value = value;
                    return option;
                }));
            } catch (_error) { suggestions.replaceChildren(); }
        }, 250);
    });

    async function explore(section, videoId = "") {
        results.replaceChildren();
        status.textContent = "Consultando…";
        try {
            const params = new URLSearchParams({ section, video_id: videoId });
            const response = await fetch(`/api/discovery/explore?${params}`);
            const payload = await response.json();
            if (!response.ok || payload.status !== "ok") throw new Error(payload.error || "La exploración no está disponible.");
            renderItems(payload.items);
        } catch (error) { status.textContent = error.message; }
    }
    document.querySelectorAll("[data-music-explore]").forEach((node) => {
        node.addEventListener("click", () => explore(node.dataset.musicExplore));
    });

    document.getElementById("officialDetailsButton")?.addEventListener("click", async () => {
        const label = document.getElementById("officialDetailsStatus");
        const input = document.getElementById("urlInput");
        const raw = input?.value || "";
        let identifier = "";
        let kind = "video";
        try {
            const parsed = new URL(raw);
            const channelId = parsed.pathname.match(/\/channel\/(UC[A-Za-z0-9_-]{22})(?:\/|$)/)?.[1];
            if (channelId) { identifier = channelId; kind = "channel"; }
            else identifier = new URLSearchParams(parsed.search).get("v") || parsed.pathname.match(/\/(?:shorts\/)?([A-Za-z0-9_-]{11})$/)?.[1] || "";
        } catch (_error) { /* Input can be incomplete. */ }
        if (!identifier) { label.textContent = "Selecciona un enlace de video o canal con ID."; return; }
        label.textContent = "Consultando…";
        try {
            const params = new URLSearchParams({ type: kind, id: identifier });
            const response = await fetch(`/api/youtube/public?${params}`);
            const data = await response.json();
            if (input?.value !== raw) return;
            label.textContent = data.status === "ok"
                ? [data.item.title, data.item.published_at.slice(0, 10), data.item.views ? `${data.item.views} vistas` : ""].filter(Boolean).join(" · ")
                : data.status === "disabled" ? "Configura YOUTUBE_DATA_API_KEY para usar esta consulta opcional." : "No se pudieron consultar datos oficiales.";
        } catch (_error) {
            if (input?.value === raw) label.textContent = "No se pudieron consultar datos oficiales.";
        }
    });
})();
