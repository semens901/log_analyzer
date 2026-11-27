```mermaid
flowchart TB
    User["User"]
    Main["__main__.py"]
    App["Application"]

    subgraph Presentation["Presentation Layer"]
        Terminal["Terminal"]
        Formatter["Formatter"]
    end

    subgraph Core["Core Layer"]
        Parser["LogParser"]
        Filter["FilterEngine"]
        Stats["Statistics"]
    end

    subgraph Models["Models"]
        Entry["LogEntry"]
        Result["ReadResult"]
    end

    subgraph DataAccess["Data Access Layer"]
        Reader["JSONReader"]
    end

    Config["Config"]
    Utils["DateTimeUtils"]

    User --> Main
    Main --> App
    App --> Terminal
    App --> Reader
    App --> Filter
    App --> Stats

    Terminal --> Formatter
    Reader --> Result
    Parser --> Entry
    Parser --> Result
    Filter --> Entry
    Stats --> Entry

    App --> Config
    Parser --> Utils
```