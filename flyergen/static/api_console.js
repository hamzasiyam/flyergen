const output = document.querySelector("#api-output");
const bodyInput = document.querySelector("#api-body");
const templateSelect = document.querySelector("#api-template");

const sampleBody = {
  flyer_number: 1,
  heading: "Summer Reading Kickoff",
  month: "July",
  day: "12",
  year: "2026",
  hour: "10",
  minute: "00",
  ampm: "AM",
  end_hour: "12",
  end_minute: "00",
  end_ampm: "PM",
  branch: "Main Library",
  location: "Community Room",
  description: "Stories, crafts, and signups for all ages.",
  cta: "Register today",
  contact_email: "library@example.com",
  contact_phone: "555-0100",
};

function writeOutput(value) {
  output.textContent = typeof value === "string"
    ? value
    : JSON.stringify(value, null, 2);
}

async function readResponse(response) {
  const text = await response.text();
  let body = text;

  try {
    body = JSON.parse(text);
  } catch (error) {
    body = text;
  }

  return {
    status: response.status,
    ok: response.ok,
    headers: {
      rateLimit: response.headers.get("X-RateLimit-Limit"),
      remaining: response.headers.get("X-RateLimit-Remaining"),
      retryAfter: response.headers.get("Retry-After"),
    },
    body,
  };
}

async function requestJson(path, options = {}) {
  const response = await fetch(path, {
    credentials: "same-origin",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  writeOutput(await readResponse(response));
}

async function loadTemplates() {
  const response = await fetch("/api/v1/templates", {
    credentials: "same-origin",
  });
  const data = await response.json();
  templateSelect.innerHTML = "";

  for (const template of data.templates) {
    const option = document.createElement("option");
    option.value = template.number;
    option.textContent = `${template.number}. ${template.name}`;
    templateSelect.append(option);
  }

  if (data.templates.length > 0) {
    sampleBody.flyer_number = data.templates[0].number;
  }
  bodyInput.value = JSON.stringify(sampleBody, null, 2);
}

templateSelect.addEventListener("change", () => {
  const body = JSON.parse(bodyInput.value);
  delete body.template;
  body.flyer_number = Number(templateSelect.value);
  bodyInput.value = JSON.stringify(body, null, 2);
});

document.querySelector("[data-action='health']").addEventListener("click", () => {
  requestJson("/api/v1/health");
});

document.querySelector("[data-action='templates']").addEventListener("click", () => {
  requestJson("/api/v1/templates");
});

document.querySelector("[data-action='me']").addEventListener("click", () => {
  requestJson("/api/v1/me");
});

document.querySelector("[data-action='status']").addEventListener("click", () => {
  requestJson("/auth/status");
});

document.querySelector("[data-action='logout']").addEventListener("click", () => {
  requestJson("/auth/logout", {method: "POST"});
});

document.querySelector("[data-action='create']").addEventListener("click", () => {
  let body;
  try {
    body = JSON.parse(bodyInput.value);
  } catch (error) {
    writeOutput({error: "invalid_json", message: error.message});
    return;
  }

  requestJson("/api/v1/flyers", {
    method: "POST",
    body: JSON.stringify(body),
  });
});

loadTemplates().catch((error) => {
  writeOutput({error: "template_load_failed", message: error.message});
});
