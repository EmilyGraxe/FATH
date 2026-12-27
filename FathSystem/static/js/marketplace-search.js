document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-suggestions]").forEach((input) => {
    const container = input.form.querySelector(".suggestions") || document.createElement("div");
    if (!container.isConnected) {
      container.className = "suggestions";
      input.insertAdjacentElement("afterend", container);
    }

    let timer;
    let controller;
    input.addEventListener("input", () => {
      window.clearTimeout(timer);
      if (controller) controller.abort();
      const query = input.value.trim();
      container.replaceChildren();
      if (query.length < 2) return;

      timer = window.setTimeout(async () => {
        controller = new AbortController();
        try {
          const url = new URL(input.dataset.suggestions, window.location.href);
          url.searchParams.set("q", query);
          const response = await fetch(url, {
            headers: { Accept: "application/json" },
            signal: controller.signal,
          });
          if (!response.ok) throw new Error(`Search suggestions failed: ${response.status}`);
          const data = await response.json();
          if (!data.suggestions.length) return;

          const list = document.createElement("div");
          list.className = "suggestion-list";
          list.setAttribute("role", "listbox");
          data.suggestions.forEach((suggestion) => {
            const option = document.createElement("button");
            option.type = "button";
            option.className = "suggestion-option";
            option.setAttribute("role", "option");
            option.textContent = suggestion;
            option.addEventListener("click", () => {
              input.value = suggestion;
              container.replaceChildren();
              input.form.requestSubmit();
            });
            list.append(option);
          });
          container.replaceChildren(list);
        } catch (error) {
          if (error.name !== "AbortError") console.error(error);
        }
      }, 180);
    });

    document.addEventListener("click", (event) => {
      if (!container.contains(event.target) && event.target !== input) {
        container.replaceChildren();
      }
    });
  });
});
