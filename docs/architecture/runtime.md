# 6. Runtime View

Describe important runtime scenarios and interactions between building blocks.

## 6.1 Example Runtime Scenario

Replace this heading with a relevant scenario from your project.

!!! example "Sample - fictional content"

    A customer looks up an order:

    ```mermaid
    sequenceDiagram
        actor Customer
        participant Web as Order tracking system
        participant Orders as Order data service
        Customer->>Web: Request order status
        Web->>Orders: Retrieve order details
        Orders-->>Web: Return status
        Web-->>Customer: Display status
    ```

## 6.2 Additional Runtime Scenarios

Add more numbered scenario headings as needed, including important error paths.
