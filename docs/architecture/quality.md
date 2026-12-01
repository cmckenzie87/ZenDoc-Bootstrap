# 10. Quality Requirements

Describe quality requirements as concrete scenarios, including how they can be
evaluated. Distinguish proposed targets from measured results.

## 10.1 Quality Requirements Overview

Summarize the quality attributes that matter for the system.

!!! example "Sample - fictional content"

    Order lookups should be responsive and should protect customer data.

## 10.2 Quality Scenarios

Describe observable scenarios and how their outcomes can be evaluated.

!!! example "Sample - fictional content"

    | Quality | Scenario | Example target |
    | --- | --- | --- |
    | Performance | A customer requests an order status under normal load. | Return a response within two seconds. |
    | Security | A user requests another customer's order. | Deny access and do not disclose the order details. |

    These targets are illustrative, not tested or agreed project requirements.
