# 3. Context and Scope

Describe the system boundary, its users, external systems, and interfaces.

## 3.1 Business Context

Identify external users and systems and the information they exchange with
the system.

!!! example "Sample - fictional content"

    Customers and support staff use the order tracking system. It retrieves
    order details from an external order data service.

    ```mermaid
    flowchart LR
        Customer[Customer] -->|Views order status| System[Order tracking system]
        Support[Support team] -->|Investigates orders| System
        System -->|Retrieves order details| Orders[Order data service]
    ```

## 3.2 Technical Context

Describe the technical channels and protocols used at the system boundary.

!!! example "Sample - fictional content"

    Customers access the web interface over HTTPS. The tracking API retrieves
    order details over an encrypted connection to the order data service.
