# Agents and the Model Context Protocol (MCP)

An agent is a language model that can call tools, observe the result of each call, and decide what to do next. The loop repeats until the model decides the task is finished or a step limit is reached.

The Model Context Protocol (MCP) is an open standard for connecting models to tools and data sources. An MCP server exposes tools, resources and prompts. An MCP client, such as an AI application, discovers them and lets the model call them in a uniform way, so one integration works with many applications.

Agents need guardrails: a maximum number of steps, timeouts for tool calls, validation of tool arguments, and human approval for actions that cannot be undone, such as sending money or deleting data.
