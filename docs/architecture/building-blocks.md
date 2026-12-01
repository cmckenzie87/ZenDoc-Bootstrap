# 5. Building Block View

Describe the system's static structure and the responsibilities and interfaces
of its building blocks. Add more detail for important components as needed.

## 5.1 Whitebox Overall System

Show how the system is decomposed into its major building blocks.

!!! example "Sample - fictional content"

    | Building block | Responsibility |
    | --- | --- |
    | Web interface | Accept order lookups and display status. |
    | Tracking API | Authorize requests and retrieve order details. |
    | Order data adapter | Communicate with the external order data service. |

    ```mermaid
    flowchart LR
        Web[Web interface] --> API[Tracking API]
        API --> Adapter[Order data adapter]
        Adapter --> Orders[External order data service]
    ```

## 5.2 Level 2

Describe the internal structure of selected level 1 building blocks.

### 5.2.1 Building Block Detail

Replace this heading with the name of a building block and describe its
internal parts and interfaces.

!!! example "Sample - fictional content"

    The tracking API includes an authorization check and an order lookup
    handler. The handler uses the order data adapter to retrieve details.

## 5.3 Level 3

Add further detail for selected level 2 building blocks when useful.

### 5.3.1 Building Block Detail

Replace this heading with the name of a lower-level building block.
