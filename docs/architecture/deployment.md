# 7. Deployment View

Describe the infrastructure, deployment environments, and where building
blocks run.

## 7.1 Infrastructure Level 1

Show the main infrastructure elements and the building blocks deployed to them.

!!! example "Sample - fictional content"

    The web interface is hosted as static files. The tracking API runs in an
    application environment that can reach the external order data service.

    ```mermaid
    flowchart LR
        Browser[Customer browser] --> Hosting[Static hosting]
        Browser --> App[Application environment: tracking API]
        App --> Orders[External order data service]
    ```

## 7.2 Infrastructure Level 2

Expand important infrastructure elements when more detail is useful.

### 7.2.1 Infrastructure Element Detail

Replace this heading with the name of an infrastructure element and describe
its internal deployment.
