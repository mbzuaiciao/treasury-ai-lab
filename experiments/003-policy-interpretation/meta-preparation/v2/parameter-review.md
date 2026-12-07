# Meta Responses request audit — configuration v2

Reviewed offline on 2026-12-07. The [create-response reference](https://dev.meta.ai/docs/api-reference/responses/create-response)
links to the [request schemas](https://dev.meta.ai/docs/api-reference/responses/schemas).
The merged issue #10 error independently confirms the rejected value. No endpoint
smoke test, entitlement check or model inference was performed for this amendment.

| Field | v2 value | Schema check |
| --- | --- | --- |
| model | muse-spark-1.3 | string |
| input | one user message, typed input_text | EasyInputMessage / InputTextContent |
| reasoning.effort | low | ReasoningEffort enum |
| temperature | 0 | number, 0–2 |
| top_p | 1 | number, >0 and <=1 |
| max_output_tokens | 2048 | integer, >=16, includes reasoning |
| tools | [] | array, no minimum length stated |
| text.format.type | text | ResponseFormatText |
| store | false | boolean |
| stream | false | boolean |
| background | false | boolean, not combined with streaming |
| truncation | disabled | supported enum value |
| service_tier | default | ServiceTier enum |
| tool_choice | omitted | optional; supplied values support auto only |

The schema's relevant definitions are CreateResponse, EasyInputMessage,
InputTextContent, Reasoning, ResponseTextParam, ToolsArray, ServiceTier and
ToolChoiceOptions. No other concrete incompatibility was established.

The [feature guide](https://dev.meta.ai/docs/protocols/responses) adds model-specific
caveats: reasoning none is unsupported, verbosity is unimplemented, and the output
budget includes reasoning. None are newly introduced: this configuration already
uses low, omits verbosity and retains the 2048 budget. Sampling guidance recommends
adjusting one control; only temperature differs from its default, while top_p
stays at 1. These recommendations are not evidence for another request change.

The [model page](https://dev.meta.ai/docs/muse-spark) lists the retained version ID.
No dated immutable weights identifier or exact generation maximum was established;
the existing limitations remain. Documentation review and mocks do not establish
runtime acceptance, entitlement or performance. Any future rejection must still
stop under the existing policy, rather than trigger parameter substitution.
