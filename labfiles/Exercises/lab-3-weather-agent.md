# Lab 3: Connect a Foundry Agent to a REST API

**Duration:** Approximately 50-60 minutes, with prerequisites completed.

## Overview

Create a weather agent in Microsoft Foundry, connect it to a public REST API using an OpenAPI tool, and chat with it through the Python application already included in the repository.

```text
Python application
    -> Foundry WeatherAgent
    -> Weather REST API
    -> Agent interprets the API response
    -> Application displays the answer
```

You do not need to write or replace the Python application in this lab.

## Prerequisites

- Visual Studio Code, Git, Azure CLI, and Python 3.13 installed.
- The workshop repository cloned locally.
- The existing `labfiles\weather-agent\weather-agent.py` application.
- A Foundry project and permission to create/run agents and create OpenAPI project connections.
- A deployed model and project region that support OpenAPI tools.
- Organization-approved access to `https://wttr.in`.

> This exercise sends location queries to a third-party service. Use public city names, not confidential or personal information. The public API's availability and rate limits are outside your control.

Reference: [Connect OpenAPI tools to Microsoft Foundry agents](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/openapi).

## Part 1: Create the agent

### 1. Open your Foundry project

1. Open [Microsoft Foundry](https://ai.azure.com).
2. Select your workshop project.
3. Open **Agents** and create an agent named `WeatherAgent`.
4. Select a model deployment that supports OpenAPI tools.

If you already created the agent, open it instead of creating another one. Portal labels may vary.

### 2. Add agent instructions

Paste the following into the agent's **Instructions** field:

```text
You are a weather assistant.

Use the Weather OpenAPI tool whenever the user asks for current weather.
For the format parameter, always use the string "3".

If the user does not provide a location, ask which city or location they mean.
Use the tool result to answer briefly.
Do not invent weather conditions or claim to have retrieved data without a successful tool result.

If the tool fails, explain that current weather could not be retrieved.
Do not substitute an answer from memory.
```

## Part 2: Add the Weather OpenAPI tool

### 3. Add a custom tool

In the agent configuration:

1. Under **Tools**, select **Add**.
2. Select **Custom > OpenAPI**, or **OpenAPI tool**.
3. Enter:

| Setting | Value |
|---|---|
| Name | `Weather` |
| Description | `Retrieve current weather for a specified location.` |
| Authentication method | `Anonymous` |

> OpenAPI describes a REST API. Do not select an OpenAI or Azure OpenAI connector from the catalog.

### 4. Create the connection

Select **Create a new connection** and enter:

| Setting | Value |
|---|---|
| Connection name | `WeatherConnection` |
| Authentication type | `Anonymous` |
| Target URL | `https://wttr.in` |

Save and select this connection for the Weather tool.

An anonymous project connection is required even though the public API does not require an API key.

> The target is not your Foundry endpoint, the GitHub schema URL, or a URL containing `/{location}`. Do not modify a shared connection without understanding which other agents use it.

### 5. Paste the OpenAPI specification

Paste this complete JSON into the **OpenAPI schema** field:

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "Weather API",
    "description": "Retrieves a short current weather report from wttr.in.",
    "version": "1.0.0"
  },
  "servers": [
    {
      "url": "https://wttr.in"
    }
  ],
  "security": [],
  "paths": {
    "/{location}": {
      "get": {
        "description": "Get current weather for a specified city or location.",
        "operationId": "GetCurrentWeather",
        "parameters": [
          {
            "name": "location",
            "in": "path",
            "description": "City or location, such as Seattle.",
            "required": true,
            "schema": {
              "type": "string"
            }
          },
          {
            "name": "format",
            "in": "query",
            "description": "Use 3 to return a short plain-text weather report.",
            "required": true,
            "schema": {
              "type": "string",
              "enum": ["3"],
              "default": "3"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "A short current weather report.",
            "content": {
              "text/plain": {
                "schema": {
                  "type": "string"
                }
              }
            }
          },
          "404": {
            "description": "Location not found."
          }
        }
      }
    }
  }
}
```

Select **Create tool** or **Update tool**, then save the agent.

This specification restricts `format` to `"3"` for a short plain-text response. This is the configuration that produced a response during the facilitator's rehearsal; the precise cause of the earlier `j1` failure was not established.

### 6. Disable other tools for this exercise

If **Web search** is attached, remove it from this workshop agent. Leave the Weather tool attached.

This isolates the REST API integration from web-search functionality.

## Part 3: Test in Foundry

### 7. Start a new conversation

In the agent playground, enter:

```text
Use the Weather tool to get the current weather in Seattle.
```

Then try:

```text
What about London?
```

### 8. Verify tool execution

Open **Traces**, select the matching request, and inspect its Weather tool step. Its name should resemble:

```text
remote_openapi.Weather_GetCurrentWeather
```

For the Seattle request, verify these arguments:

```json
{
  "location": "Seattle",
  "format": "3"
}
```

Inspect the returned tool data and compare it with the agent's answer.

> A fluent answer or green trace icon alone does not establish API success. Confirm that the tool returned weather data.

**Checkpoint:** The agent retrieves weather using the REST API in the playground.

## Part 4: Run the existing Python application

### 9. Open the application folder

In VS Code, open your workshop repository.

Navigate to:

```text
labfiles\weather-agent
```

Right-click **weather-agent** and select **Open in Integrated Terminal**.

The application code is already supplied in `weather-agent.py`; do not replace it.

### 10. Prepare the Python environment

If this folder already has a working `.venv`, reuse it. Otherwise, run:

```powershell
py -3.13 -m venv .venv
```

After creation succeeds, install the dependencies using the repository's `requirements.txt`, if supplied:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If no requirements file is provided, the workshop's generated agent-client sample uses:

```powershell
.\.venv\Scripts\python.exe -m pip install "azure-ai-projects>=2.1.0" azure-identity
```

Use the provided requirements file when available; do not run both installation alternatives unnecessarily.

In VS Code, select **Ctrl+Shift+P > Python: Select Interpreter** and choose this folder's `.venv\Scripts\python.exe`.

### 11. Verify Azure sign-in

If you are already signed in, verify the selected account:

```powershell
az account show --query "{Subscription:name, TenantId:tenantId}" --output table
```

If you are not signed in, run:

```powershell
az login
```

Use the intended tenant/subscription. Your signed-in identity also needs access to invoke the agent.

### 12. Configure the existing application's connection

Open `weather-agent.py` and identify how it loads its project endpoint and agent name.

Use your own Foundry project endpoint and the exact saved agent name:

```text
Project endpoint:
https://YOUR-RESOURCE.services.ai.azure.com/api/projects/YOUR-PROJECT

Agent name:
WeatherAgent
```

**If the application defines `endpoint` and `agent_name` directly**, update those existing assignments:

```python
endpoint = "https://YOUR-RESOURCE.services.ai.azure.com/api/projects/YOUR-PROJECT"
agent_name = "WeatherAgent"
```

**If the application reads `FOUNDRY_PROJECT_ENDPOINT` and `FOUNDRY_AGENT_NAME` from environment variables**, set them in the terminal:

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "https://YOUR-RESOURCE.services.ai.azure.com/api/projects/YOUR-PROJECT"
$env:FOUNDRY_AGENT_NAME = "WeatherAgent"
```

Replace the example endpoint with your actual project endpoint. Follow the configuration method used by your existing code, not both alternatives. Terminal environment variables must be set again in a new terminal.

> This is the Foundry project endpoint, not the `/openai/v1/` inference URL from Labs 1 and 2. No API key needs to be pasted into this application when using its supplied Entra authentication.

### 13. Start the chat

Run:

```powershell
.\.venv\Scripts\python.exe weather-agent.py
```

Enter:

```text
What is the current weather in Seattle?
```

Then:

```text
What about London?
```

To exit:

```text
quit
```

The supplied interactive application should reuse a conversation across turns. Restarting it starts a new conversation.

### 14. Confirm the application calls the API through the agent

Return to **WeatherAgent > Traces** in Foundry.

Find the application request and confirm:

1. The Weather tool was invoked.
2. Its arguments identify the requested city and `"format": "3"`.
3. The tool returned weather data.
4. The answer reflects that result.

**Checkpoint:** The local Python application invokes the saved agent, which calls the external REST API.

## Troubleshooting

| Symptom | Action |
|---|---|
| Python 3.13 is not found | Install the workshop's Python version using your approved process. |
| `.venv\Scripts\python.exe` is missing | Check the terminal folder and whether environment creation succeeded. |
| `ModuleNotFoundError` | Install dependencies with the same `.venv` interpreter used to run the application. |
| Missing endpoint environment variable | Set the variables in the terminal running the application, if the code uses them. |
| Authentication error | Check Azure CLI sign-in and tenant. |
| Authorization error | Check your identity's Foundry project permissions. |
| SDK method or argument error | Compare dependencies and invocation code with **Continue in code** for this agent. |
| `tool_user_error` or remote tool call failed | Inspect the tool trace, anonymous connection, schema, and public API availability. |
| Agent answers without the tool | Check saved instructions, attached tool, and whether Web search is disabled. Start a new conversation. |
| `429` | Follow retry guidance and identify whether the model deployment or external API is throttling. |

To independently test the public endpoint from your laptop:

```powershell
curl.exe --max-time 20 --include "https://wttr.in/Seattle?format=3"
```

> A successful laptop request does not establish that the Foundry service can reach the same API.

## Completion checklist

- [ ] Agent instructions require Weather tool use for current weather.
- [ ] Anonymous connection targets `https://wttr.in`.
- [ ] OpenAPI schema restricts `format` to `"3"`.
- [ ] Playground trace shows a successful API result.
- [ ] Existing Python application connects to the correct project and agent.
- [ ] Interactive questions and follow-up questions work.
- [ ] Application traces show successful Weather tool execution.

## Key takeaway and cleanup

The Python application calls your saved Foundry agent. Foundry executes the configured OpenAPI operation, and the model uses its result to answer. The application does not implement the weather HTTP request locally.

Production business APIs require appropriate authentication, authorization, input validation, monitoring, and confirmation for consequential actions. Anonymous access is used here only for the public weather API.

Keep `.venv`, local credentials, and sensitive configuration out of Git. Do not delete shared connections, agents, or resource groups needed by other exercises. Clean up only workshop resources you own and no longer require.
