"""
generate_data.py
Generates a 100-row verified Computer Science facts dataset (data/topic_facts.csv)
for Assignment AI-30: MCQ Quiz Generator from Question Bank.

Columns: fact_id, subject, topic, fact, difficulty
Includes 97 standard verified CS facts plus 3 intentional edge-case rows
(a very short fact and two contradicting facts) for testing as required by AI-30.
"""

import os
import pandas as pd

FACTS_DATA = [
    # ==================== DBMS (20 facts) ====================
    ("DBMS", "Normalization", "First Normal Form (1NF) requires that every column in a relational table holds only atomic, indivisible values and that there are no repeating groups.", "Easy"),
    ("DBMS", "Normalization", "Second Normal Form (2NF) eliminates partial dependencies by requiring that every non-prime attribute is fully functionally dependent on the entire primary key.", "Medium"),
    ("DBMS", "Normalization", "Third Normal Form (3NF) removes transitive dependencies so that non-prime attributes depend only on candidate keys and not on other non-prime attributes.", "Medium"),
    ("DBMS", "Normalization", "Boyce-Codd Normal Form (BCNF) is a stricter version of 3NF where every determinant in a non-trivial functional dependency must be a superkey.", "Hard"),
    ("DBMS", "Keys", "A primary key uniquely identifies each tuple in a relation and cannot contain NULL values.", "Easy"),
    ("DBMS", "Keys", "A foreign key is an attribute or set of attributes in one table that references the primary key of another table to enforce referential integrity.", "Easy"),
    ("DBMS", "Keys", "A candidate key is a minimal superkey, meaning no proper subset of its attributes can uniquely identify a tuple.", "Medium"),
    ("DBMS", "Transactions", "ACID stands for Atomicity, Consistency, Isolation, and Durability, the four core properties guaranteeing reliable database transactions.", "Easy"),
    ("DBMS", "Transactions", "Atomicity ensures that a transaction is treated as an all-or-nothing unit, so either all its operations commit or none take effect.", "Easy"),
    ("DBMS", "Transactions", "The Serializable isolation level prevents dirty reads, non-repeatable reads, and phantom reads by making concurrent transactions appear to execute serially.", "Hard"),
    ("DBMS", "Transactions", "Two-Phase Locking (2PL) guarantees conflict serializability by separating a transaction into a growing phase that acquires locks and a shrinking phase that releases them.", "Hard"),
    ("DBMS", "Indexing", "A B+ Tree index stores all data pointers only in its leaf nodes, which are linked together sequentially to speed up range queries.", "Medium"),
    ("DBMS", "Indexing", "A clustered index determines the physical storage order of rows in a table, so a table can have at most one clustered index.", "Medium"),
    ("DBMS", "SQL", "The SQL HAVING clause filters grouped rows after aggregation, whereas the WHERE clause filters individual rows before grouping.", "Easy"),
    ("DBMS", "SQL", "An INNER JOIN returns only the rows where there is a matching key value in both joined tables.", "Easy"),
    ("DBMS", "SQL", "A LEFT OUTER JOIN returns all rows from the left table and the matched rows from the right table, filling unmatched right-table columns with NULL.", "Easy"),
    ("DBMS", "Concurrency", "A dirty read occurs when a transaction reads data that has been modified by another uncommitted transaction that might later roll back.", "Medium"),
    ("DBMS", "Concurrency", "A phantom read occurs when a transaction re-executes a range query and finds new rows inserted by another committed transaction.", "Hard"),
    ("DBMS", "Recovery", "Write-Ahead Logging (WAL) requires log records describing a change to be flushed to stable storage before the corresponding dirty data page is written to disk.", "Hard"),
    ("DBMS", "Architecture", "The three-schema architecture separates a database into external (view), conceptual (logical), and internal (physical) levels to achieve data independence.", "Medium"),

    # ==================== OS (20 facts) ====================
    ("OS", "Processes", "A Process Control Block (PCB) stores essential process metadata including process ID, state, program counter, CPU registers, and memory limits.", "Easy"),
    ("OS", "Processes", "A thread is the smallest unit of CPU execution within a process and shares code, data, and open files with peer threads while keeping its own stack and registers.", "Easy"),
    ("OS", "CPU Scheduling", "Shortest Job First (SJF) scheduling is provably optimal for minimizing average waiting time when all processes are available simultaneously.", "Medium"),
    ("OS", "CPU Scheduling", "Round Robin scheduling assigns a fixed time quantum to each process in a circular ready queue, making it well-suited for time-sharing systems.", "Easy"),
    ("OS", "CPU Scheduling", "Starvation occurs in priority scheduling when low-priority processes wait indefinitely; aging solves it by gradually increasing a waiting process's priority.", "Medium"),
    ("OS", "Deadlocks", "The four Coffman conditions necessary for a deadlock are mutual exclusion, hold and wait, no preemption, and circular wait.", "Easy"),
    ("OS", "Deadlocks", "The Banker's Algorithm avoids deadlock by checking whether granting a resource request leaves the system in a safe state.", "Hard"),
    ("OS", "Memory Management", "Paging eliminates external fragmentation by dividing physical memory into fixed-size frames and logical memory into equal-sized pages.", "Medium"),
    ("OS", "Memory Management", "Thrashing happens when a system spends more time swapping pages between RAM and disk than executing actual process instructions.", "Medium"),
    ("OS", "Memory Management", "Belady's Anomaly is the phenomenon where increasing the number of page frames can increase the number of page faults under FIFO page replacement.", "Hard"),
    ("OS", "Memory Management", "A Translation Lookaside Buffer (TLB) is a fast associative hardware cache that stores recent virtual-to-physical page translations.", "Medium"),
    ("OS", "Synchronization", "A binary semaphore can take only the values 0 or 1 and is commonly used to enforce mutual exclusion around a critical section.", "Easy"),
    ("OS", "Synchronization", "A race condition occurs when the final outcome of concurrent processes depends on the unpredictable order in which they access shared data.", "Easy"),
    ("OS", "Synchronization", "Peterson's solution provides a classic software-based mutual exclusion algorithm for two processes using two shared variables: turn and flag.", "Hard"),
    ("OS", "File Systems", "An inode in Unix-like file systems stores file metadata such as permissions, owner, size, and disk block pointers, but not the filename itself.", "Medium"),
    ("OS", "Disk Scheduling", "The SCAN (Elevator) disk scheduling algorithm moves the disk arm in one direction servicing requests until the end, then reverses direction.", "Medium"),
    ("OS", "Virtual Memory", "Demand paging loads a page into physical memory only when a page fault indicates that the running program actually references that page.", "Easy"),
    ("OS", "System Calls", "A system call transitions the CPU from user mode to kernel mode via a software interrupt or trap so the OS can safely perform privileged operations.", "Medium"),
    ("OS", "IPC", "Shared memory is generally the fastest inter-process communication mechanism because processes exchange data directly in RAM without kernel copying after setup.", "Hard"),
    ("OS", "Virtualization", "A Type-1 (bare-metal) hypervisor runs directly on host hardware without a host operating system, whereas a Type-2 hypervisor runs atop a host OS.", "Easy"),

    # ==================== Computer Networks (20 facts) ====================
    ("Computer Networks", "OSI Model", "The OSI model consists of seven layers: Physical, Data Link, Network, Transport, Session, Presentation, and Application.", "Easy"),
    ("Computer Networks", "OSI Model", "The Network layer (Layer 3) is responsible for logical addressing (IP) and routing packets across interconnected networks.", "Easy"),
    ("Computer Networks", "OSI Model", "The Data Link layer (Layer 2) handles framing, MAC addressing, and error detection between directly connected nodes.", "Easy"),
    ("Computer Networks", "Transport Layer", "TCP is a connection-oriented transport protocol that guarantees reliable, ordered delivery using sequence numbers, acknowledgments, and retransmissions.", "Easy"),
    ("Computer Networks", "Transport Layer", "UDP is a connectionless transport protocol with low overhead that does not guarantee packet delivery, ordering, or congestion control.", "Easy"),
    ("Computer Networks", "Transport Layer", "TCP establishes a connection using a three-way handshake consisting of SYN, SYN-ACK, and ACK segments.", "Easy"),
    ("Computer Networks", "Transport Layer", "TCP congestion control uses Slow Start to grow the congestion window exponentially until it reaches the slow-start threshold (ssthresh).", "Hard"),
    ("Computer Networks", "Application Layer", "DNS translates human-readable domain names into IP addresses and primarily uses UDP port 53 for standard queries.", "Easy"),
    ("Computer Networks", "Application Layer", "HTTP is a stateless application-layer protocol, meaning each client request is processed independently without retaining prior session state on the server.", "Easy"),
    ("Computer Networks", "Application Layer", "HTTPS secures HTTP traffic by layering it over TLS/SSL to provide encryption, data integrity, and server authentication on port 443.", "Easy"),
    ("Computer Networks", "IP Addressing", "IPv4 addresses are 32 bits long, whereas IPv6 addresses are 128 bits long to solve IPv4 address exhaustion.", "Easy"),
    ("Computer Networks", "IP Addressing", "CIDR (Classless Inter-Domain Routing) uses variable-length subnet masks written with a slash prefix (e.g., /24) to allocate IP space efficiently.", "Medium"),
    ("Computer Networks", "Routing", "OSPF is a link-state interior routing protocol that uses Dijkstra's shortest-path algorithm to compute routing tables.", "Medium"),
    ("Computer Networks", "Routing", "BGP (Border Gateway Protocol) is the path-vector exterior gateway protocol used to exchange routing information between autonomous systems on the Internet.", "Hard"),
    ("Computer Networks", "Protocols", "ARP (Address Resolution Protocol) maps a known IPv4 address to its corresponding physical MAC address on a local area network.", "Medium"),
    ("Computer Networks", "Protocols", "DHCP dynamically assigns IP addresses, subnet masks, default gateways, and DNS servers to hosts using the DORA (Discover, Offer, Request, Acknowledge) process.", "Medium"),
    ("Computer Networks", "Switching", "A Layer 2 Ethernet switch forwards frames selectively to specific ports using a MAC address table, reducing collision domains to one per port.", "Medium"),
    ("Computer Networks", "Error Control", "CRC (Cyclic Redundancy Check) treats a data frame as a binary polynomial and appends a remainder to detect burst errors during transmission.", "Hard"),
    ("Computer Networks", "Security", "A public-key (asymmetric) cryptosystem uses a public key for encryption or signature verification and a mathematically linked private key for decryption or signing.", "Medium"),
    ("Computer Networks", "MAC Protocols", "CSMA/CD (Carrier Sense Multiple Access with Collision Detection) was used in wired half-duplex Ethernet, while Wi-Fi uses CSMA/CA (Collision Avoidance).", "Hard"),

    # ==================== Data Structures & Algorithms (20 facts) ====================
    ("DSA", "Arrays & Lists", "Accessing an element by index in a contiguous array takes O(1) time, whereas searching an unsorted singly linked list takes O(n) time.", "Easy"),
    ("DSA", "Stacks & Queues", "A stack follows the Last-In, First-Out (LIFO) principle, where both push and pop operations occur at the top.", "Easy"),
    ("DSA", "Stacks & Queues", "A queue follows the First-In, First-Out (FIFO) principle, adding elements at the rear (enqueue) and removing them from the front (dequeue).", "Easy"),
    ("DSA", "Trees", "In a Binary Search Tree (BST), every node in the left subtree has a key smaller than the root, and every node in the right subtree has a key greater than the root.", "Easy"),
    ("DSA", "Trees", "An in-order traversal of a valid Binary Search Tree visits all nodes in strictly non-decreasing sorted order.", "Easy"),
    ("DSA", "Trees", "An AVL tree is a self-balancing BST where the height difference (balance factor) between left and right subtrees of any node is at most 1.", "Medium"),
    ("DSA", "Heaps", "In a binary min-heap, the smallest element is always at the root, allowing O(1) lookup of the minimum and O(log n) insertion or extraction.", "Medium"),
    ("DSA", "Hashing", "A hash table provides O(1) average-case time complexity for search, insert, and delete operations when using a good hash function and low load factor.", "Easy"),
    ("DSA", "Sorting", "Merge Sort is a stable, divide-and-conquer sorting algorithm with guaranteed O(n log n) time complexity in best, average, and worst cases.", "Medium"),
    ("DSA", "Sorting", "Quick Sort has an average time complexity of O(n log n) but degrades to O(n^2) in the worst case when pivot choices are consistently unbalanced.", "Medium"),
    ("DSA", "Sorting", "Comparison-based sorting algorithms have a proven lower bound of Omega(n log n) comparisons in the worst case.", "Hard"),
    ("DSA", "Graphs", "Breadth-First Search (BFS) explores a graph level by level using a queue and finds the shortest path in terms of edge count in an unweighted graph.", "Easy"),
    ("DSA", "Graphs", "Depth-First Search (DFS) explores as far as possible along each branch using recursion or a stack and is commonly used for cycle detection and topological sorting.", "Easy"),
    ("DSA", "Graphs", "Dijkstra's algorithm finds single-source shortest paths in weighted graphs with non-negative edge weights but can fail if negative edge weights exist.", "Medium"),
    ("DSA", "Graphs", "Bellman-Ford computes single-source shortest paths in graphs with negative edge weights and can detect negative-weight cycles in O(VE) time.", "Hard"),
    ("DSA", "Graphs", "Kruskal's algorithm builds a Minimum Spanning Tree by sorting edges by weight and adding the smallest edge that does not form a cycle, using Disjoint Set Union (DSU).", "Medium"),
    ("DSA", "Dynamic Programming", "Dynamic programming applies to problems exhibiting both optimal substructure and overlapping subproblems.", "Medium"),
    ("DSA", "Dynamic Programming", "Memoization is a top-down dynamic programming technique that caches results of recursive subproblem calls, whereas tabulation builds solutions bottom-up.", "Medium"),
    ("DSA", "Complexity", "Big-O notation describes an asymptotic upper bound on an algorithm's growth rate as input size approaches infinity.", "Easy"),
    ("DSA", "Strings", "The Knuth-Morris-Pratt (KMP) string matching algorithm achieves O(n + m) time by precomputing a Longest Prefix Suffix (LPS) table to avoid redundant comparisons.", "Hard"),

    # ==================== Machine Learning & AI (17 facts) ====================
    ("Machine Learning", "Fundamentals", "Supervised learning trains models on labeled input-output pairs, whereas unsupervised learning discovers hidden patterns in unlabeled data.", "Easy"),
    ("Machine Learning", "Evaluation", "Overfitting occurs when a model memorizes training data noise, resulting in low training error but high error on unseen test data.", "Easy"),
    ("Machine Learning", "Evaluation", "Precision is the ratio of true positives to all predicted positives, while recall is the ratio of true positives to all actual positives.", "Medium"),
    ("Machine Learning", "Evaluation", "The F1-score is the harmonic mean of precision and recall, making it useful for evaluating classifiers on imbalanced datasets.", "Medium"),
    ("Machine Learning", "Regularization", "L1 regularization (Lasso) adds the absolute values of weights to the loss function and encourages sparsity by driving some weights to zero.", "Medium"),
    ("Machine Learning", "Regularization", "L2 regularization (Ridge) penalizes the squared magnitude of weights, shrinking them smoothly without typically setting them exactly to zero.", "Medium"),
    ("Machine Learning", "Optimization", "Gradient descent updates model parameters iteratively in the opposite direction of the loss function's gradient scaled by the learning rate.", "Easy"),
    ("Machine Learning", "Models", "Random Forest is a bagging ensemble method that combines multiple decision trees trained on bootstrapped samples and random feature subsets to reduce variance.", "Medium"),
    ("Machine Learning", "Models", "Support Vector Machines (SVM) find the separating hyperplane that maximizes the margin between the nearest data points (support vectors) of each class.", "Medium"),
    ("Machine Learning", "Models", "K-Means clustering partitions data into k clusters by iteratively assigning points to the nearest centroid and recomputing centroids.", "Easy"),
    ("Machine Learning", "Neural Networks", "Backpropagation computes the gradient of the loss with respect to each neural network weight by applying the chain rule from output layer to input layer.", "Medium"),
    ("Machine Learning", "Neural Networks", "The ReLU activation function outputs max(0, x), helping mitigate the vanishing gradient problem in deep neural networks.", "Easy"),
    ("Machine Learning", "Deep Learning", "Dropout is a regularization technique that randomly zeroes a fraction of neuron activations during training to prevent co-adaptation.", "Medium"),
    ("Machine Learning", "Transformers", "Self-attention allows a Transformer model to weigh the relevance of every token in a sequence relative to every other token in parallel.", "Hard"),
    ("Machine Learning", "LLMs", "Retrieval-Augmented Generation (RAG) improves LLM factual accuracy by retrieving relevant external documents and supplying them as context at inference time.", "Medium"),
    ("Machine Learning", "LLMs", "Temperature controls randomness in LLM token sampling: lower temperatures make outputs more deterministic, while higher temperatures increase diversity.", "Easy"),
    ("Machine Learning", "Bias-Variance", "High bias causes underfitting by making overly simplistic assumptions, while high variance causes overfitting due to excessive sensitivity to training data fluctuations.", "Hard"),

    # ==================== Edge Cases (3 facts for AI-30 Testing) ====================
    # Edge Case 1: Very short fact (explicitly required by AI-30 Section 06)
    ("Edge Cases", "Short Fact Test", "RAM is volatile.", "Easy"),
    # Edge Case 2 & 3: Two facts that contradict each other (explicitly required by AI-30 Section 06)
    ("Edge Cases", "Contradiction Test", "TCP is a connectionless protocol that does not perform a handshake before sending packets.", "Medium"),
    ("Edge Cases", "Contradiction Test", "TCP is a connection-oriented protocol that requires a three-way handshake before sending data.", "Medium"),
]


def main():
    os.makedirs("data", exist_ok=True)
    rows = []
    for idx, (subject, topic, fact, difficulty) in enumerate(FACTS_DATA, start=1):
        rows.append(
            {
                "fact_id": f"FACT{idx:03d}",
                "subject": subject,
                "topic": topic,
                "fact": fact,
                "difficulty": difficulty,
            }
        )

    df = pd.DataFrame(rows)
    output_path = os.path.join("data", "topic_facts.csv")
    df.to_csv(output_path, index=False, encoding="utf-8")
    print(f"Success! Created {len(df)} records in {output_path}")
    print("\nSummary by Subject:")
    print(df["subject"].value_counts().to_string())
    print("\nSummary by Difficulty:")
    print(df["difficulty"].value_counts().to_string())


if __name__ == "__main__":
    main()
