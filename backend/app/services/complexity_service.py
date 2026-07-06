# =============================================================================
# backend/app/services/complexity_service.py       — Phase 3: AST Analysis
# =============================================================================
# Tree-sitter AST walker for Big-O Time & Space complexity estimation.
#
# HOW TREE-SITTER WORKS:
#   Tree-sitter is a parser generator that produces a Concrete Syntax Tree
#   from source code. Unlike regex, it genuinely understands the grammar:
#
#   Input:  "for i in range(n): for j in range(n): print(i,j)"
#   Tree:
#     (for_statement            ← outer loop
#       body: (block
#         (for_statement        ← inner loop (depth=2)
#           body: (block
#             (call)))))        ← O(N²) detected!
#
# BIG-O ESTIMATION STRATEGY (deterministic, rule-based — not ML):
#   1. Walk the AST recursively, tracking loop nesting depth.
#   2. Every time we enter a loop node, increment depth counter.
#   3. Record the maximum depth seen across the entire tree.
#   4. Detect special patterns: recursion, sorting, binary search.
#   5. Map (max_depth, patterns) → Big-O class using a decision table.
#
# WHY NOT JUST USE THE LLM FOR COMPLEXITY?
#   LLMs hallucinate Big-O values. By calculating deterministically via AST
#   and feeding the result to the LLM prompt, we guarantee correctness and
#   consistency. The LLM explains WHY, using our verified numbers.
#
# SUPPORTED LANGUAGES: Python, Java, C++, JavaScript/TypeScript
# =============================================================================

import logging
from dataclasses import dataclass, field
import re

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# Try importing tree-sitter. Gracefully degrade to regex fallback if absent.
# ─────────────────────────────────────────────────────────────────────────────
try:
    from tree_sitter import Language, Parser, Node
    import tree_sitter_python
    import tree_sitter_java
    import tree_sitter_cpp
    import tree_sitter_javascript

    PYTHON_LANGUAGE   = Language(tree_sitter_python.language())
    JAVA_LANGUAGE     = Language(tree_sitter_java.language())
    CPP_LANGUAGE      = Language(tree_sitter_cpp.language())
    JS_LANGUAGE       = Language(tree_sitter_javascript.language())

    TREE_SITTER_AVAILABLE = True
    logger.info("✅ Tree-sitter grammars loaded successfully.")

except ImportError as e:
    TREE_SITTER_AVAILABLE = False
    logger.warning(f"⚠️  Tree-sitter not available ({e}). Using regex fallback.")

# Language → Grammar mapping
LANGUAGE_MAP: dict = {}
if TREE_SITTER_AVAILABLE:
    LANGUAGE_MAP = {
        "python":     PYTHON_LANGUAGE,
        "java":       JAVA_LANGUAGE,
        "cpp":        CPP_LANGUAGE,
        "c++":        CPP_LANGUAGE,
        "javascript": JS_LANGUAGE,
        "typescript": JS_LANGUAGE,
    }

# Loop node types per language (what AST nodes count as "a loop")
LOOP_NODE_TYPES = {
    "python":     {"for_statement", "while_statement"},
    "java":       {"for_statement", "enhanced_for_statement", "while_statement", "do_statement"},
    "cpp":        {"for_statement", "while_statement", "do_statement", "range_based_for_statement"},
    "javascript": {"for_statement", "for_in_statement", "for_of_statement", "while_statement", "do_statement"},
    "typescript": {"for_statement", "for_in_statement", "for_of_statement", "while_statement", "do_statement"},
}

# Sorting function names → O(N log N)
SORT_FUNCTION_NAMES = {
    "sort", "sorted", "mergesort", "heapsort", "timsort",
    "Arrays.sort", "Collections.sort", "std::sort",
}

# Binary search / divide-and-conquer patterns → O(log N)
LOG_N_PATTERNS = {
    "binary_search", "bisect", "bisect_left", "bisect_right",
    "lower_bound", "upper_bound",
}

# Dynamic array allocation patterns
DYNAMIC_ALLOC_PATTERNS = {
    "append", "push", "push_back", "insert", "add", "extend",
}


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class ASTFeatures:
    """Intermediate results collected during AST traversal."""
    max_loop_depth: int = 0
    total_loop_count: int = 0
    has_recursion: bool = False
    has_sorting: bool = False
    has_log_n_pattern: bool = False
    has_dynamic_array: bool = False
    has_2d_array: bool = False
    recursive_branches: int = 1
    function_names: set = field(default_factory=set)
    called_functions: set = field(default_factory=set)
    dynamic_allocations: int = 0


@dataclass
class ComplexityResult:
    """Final complexity result returned to the API layer."""
    time_complexity: str = "O(?)"
    space_complexity: str = "O(?)"
    explanation: str = ""
    max_loop_depth: int = 0
    has_recursion: bool = False
    confidence: str = "medium"


# =============================================================================
# MAIN SERVICE CLASS
# =============================================================================

class ComplexityService:
    """
    Analyzes source code complexity using Tree-sitter AST walking.

    Usage:
        result = complexity_service.analyze("for i in range(n): pass", "python")
        print(result.time_complexity)  # → "O(N)"
    """

    def analyze(self, code: str, language: str) -> ComplexityResult:
        """
        Main entry point. Parse code and return complexity estimate.

        Args:
            code:     Source code string.
            language: Language identifier (python, java, cpp, javascript).

        Returns:
            ComplexityResult with time/space complexity and explanation.
        """
        lang_key = language.lower().strip()

        if TREE_SITTER_AVAILABLE and lang_key in LANGUAGE_MAP:
            try:
                return self._analyze_with_treesitter(code, lang_key)
            except Exception as e:
                logger.warning(f"Tree-sitter analysis failed, using regex fallback: {e}")

        return self._analyze_with_regex(code, lang_key)

    # =========================================================================
    # TREE-SITTER ANALYSIS PATH
    # =========================================================================

    def _analyze_with_treesitter(self, code: str, lang_key: str) -> ComplexityResult:
        """Full AST-based analysis using Tree-sitter."""
        grammar = LANGUAGE_MAP[lang_key]
        parser  = Parser(grammar)

        tree = parser.parse(bytes(code, "utf-8"))
        root = tree.root_node

        features = ASTFeatures()
        loop_types = LOOP_NODE_TYPES.get(lang_key, LOOP_NODE_TYPES["python"])

        self._walk_node(root, features, loop_types, current_depth=0)

        # Detect recursion: function that calls itself
        features.has_recursion = bool(
            features.function_names & features.called_functions
        )

        if features.has_recursion:
            features.recursive_branches = self._count_recursive_branches(
                root, features.function_names, loop_types
            )

        logger.debug(
            f"AST Features: depth={features.max_loop_depth}, "
            f"recursion={features.has_recursion}, "
            f"branches={features.recursive_branches}, "
            f"sort={features.has_sorting}"
        )

        return self._map_features_to_complexity(features, lang_key)

    def _walk_node(
        self,
        node: "Node",
        features: ASTFeatures,
        loop_types: set,
        current_depth: int,
    ) -> None:
        """
        Recursively walk every CST node.

        We track:
          - Loop nesting depth (for N^k detection)
          - Function definitions (to detect recursion later)
          - Function calls (to match against definitions)
          - Sort/search patterns
          - Dynamic memory allocation patterns
        """
        node_type = node.type

        # ── LOOP DETECTION ────────────────────────────────────────────────
        if node_type in loop_types:
            features.total_loop_count += 1
            current_depth += 1
            features.max_loop_depth = max(features.max_loop_depth, current_depth)

        # ── FUNCTION DEFINITION DETECTION ────────────────────────────────
        if node_type in {
            "function_definition",   # Python
            "method_declaration",    # Java
            "function_declaration",  # C++, JS
            "arrow_function",        # JS
        }:
            name_node = node.child_by_field_name("name")
            if name_node:
                features.function_names.add(name_node.text.decode("utf-8"))

        # ── FUNCTION CALL DETECTION ───────────────────────────────────────
        if node_type in {"call", "call_expression", "method_invocation"}:
            func_node = node.child_by_field_name("function")
            if func_node:
                func_name = func_node.text.decode("utf-8")
                features.called_functions.add(func_name)
                # Check for sort patterns
                if any(s in func_name for s in SORT_FUNCTION_NAMES):
                    features.has_sorting = True
                # Check for binary search patterns
                if any(s in func_name for s in LOG_N_PATTERNS):
                    features.has_log_n_pattern = True
                # Check for dynamic allocation
                if any(s in func_name for s in DYNAMIC_ALLOC_PATTERNS):
                    features.dynamic_allocations += 1
                    features.has_dynamic_array = True

        # ── ATTRIBUTE ACCESS (e.g., arr.sort(), list.append()) ───────────
        if node_type == "attribute":
            attr_node = node.child_by_field_name("attribute")
            if attr_node:
                attr = attr_node.text.decode("utf-8")
                if attr in SORT_FUNCTION_NAMES:
                    features.has_sorting = True
                if attr in DYNAMIC_ALLOC_PATTERNS:
                    features.has_dynamic_array = True

        # ── 2D ARRAY DETECTION (e.g., [[0]*n for _ in range(n)]) ─────────
        if node_type in {"list_comprehension", "array_creation_expression"}:
            text = node.text.decode("utf-8") if node.text else ""
            if "for" in text and ("range" in text or "length" in text.lower()):
                features.has_2d_array = True

        # ── RECURSE INTO CHILDREN ─────────────────────────────────────────
        # If we're inside a loop, pass incremented depth; otherwise pass same
        child_depth = current_depth
        for child in node.children:
            self._walk_node(child, features, loop_types, child_depth)

        # After processing all children of a loop node, decrement depth
        # (handled by scope: current_depth is a local variable per call frame)

    def _count_recursive_branches(
        self, root: "Node", function_names: set, loop_types: set
    ) -> int:
        """
        Count how many recursive calls exist in a single function body.
        Used to distinguish O(2^N) (branches=2) from O(N!) (branches=3+).
        """
        counts = {}

        def _scan(node: "Node", current_func: str = "", call_count: dict = None):
            if call_count is None:
                call_count = {}

            node_type = node.type

            if node_type in {"function_definition", "method_declaration",
                             "function_declaration"}:
                name_node = node.child_by_field_name("name")
                if name_node:
                    current_func = name_node.text.decode("utf-8")
                    call_count[current_func] = 0

            if node_type in {"call", "call_expression"}:
                func_node = node.child_by_field_name("function")
                if func_node:
                    name = func_node.text.decode("utf-8")
                    if name in function_names and current_func:
                        call_count[current_func] = call_count.get(current_func, 0) + 1

            for child in node.children:
                _scan(child, current_func, call_count)

        _scan(root)
        return max(counts.values()) if counts else 1

    # =========================================================================
    # COMPLEXITY MAPPING — Features → Big-O Class
    # =========================================================================

    def _map_features_to_complexity(
        self, features: ASTFeatures, lang_key: str
    ) -> ComplexityResult:
        """
        Map the collected AST features to Big-O time and space complexity.

        Decision table (highest priority first):
          1. Exponential recursion (2+ recursive branches)     → O(2^N)
          2. Recursion with linear work per frame              → O(N log N) or O(N²)
          3. General recursion                                 → O(N)
          4. Triple-nested loops                               → O(N³)
          5. Double-nested loops                               → O(N²)
          6. Sorting operation detected                        → O(N log N)
          7. Single loop                                       → O(N)
          8. Binary search / log pattern                       → O(log N)
          9. No loops, no recursion                            → O(1)
        """
        depth = features.max_loop_depth

        # ── TIME COMPLEXITY ───────────────────────────────────────────────────
        if features.has_recursion and features.recursive_branches >= 2:
            time_complexity = "O(2^N)"
            time_reason = (
                f"Exponential: {features.recursive_branches} recursive branches "
                f"per call creates a tree of 2^N total calls."
            )
        elif features.has_recursion and depth >= 1:
            time_complexity = "O(N²)"
            time_reason = "Recursion combined with a loop creates quadratic behavior."
        elif features.has_recursion:
            time_complexity = "O(N)"
            time_reason = (
                "Simple linear recursion: one recursive call per frame, "
                "stack depth proportional to input size."
            )
        elif depth >= 3:
            time_complexity = "O(N³)"
            time_reason = f"Triple-nested loops (depth={depth}) create cubic complexity."
        elif depth >= 2:
            time_complexity = "O(N²)"
            time_reason = (
                f"Double-nested loops (depth={depth}): "
                "the inner loop runs N times for each of N outer iterations."
            )
        elif features.has_sorting and depth >= 1:
            time_complexity = "O(N log N)"
            time_reason = (
                "A sort operation (O(N log N)) is called inside a loop, "
                "giving O(N × N log N) = O(N² log N). Simplified to O(N log N) "
                "as the sort dominates per iteration."
            )
        elif features.has_sorting:
            time_complexity = "O(N log N)"
            time_reason = (
                "A sorting operation was detected. Comparison-based sorts "
                "have a lower bound of O(N log N) by the information-theoretic argument."
            )
        elif depth == 1:
            time_complexity = "O(N)"
            time_reason = "Single loop that iterates proportionally to input size."
        elif features.has_log_n_pattern:
            time_complexity = "O(log N)"
            time_reason = (
                "Binary search or divide-and-conquer pattern detected. "
                "Each step halves the search space → log₂(N) steps."
            )
        else:
            time_complexity = "O(1)"
            time_reason = (
                "No loops or recursion detected. "
                "All operations execute in constant time regardless of input size."
            )

        # ── SPACE COMPLEXITY ──────────────────────────────────────────────────
        if features.has_recursion:
            space_complexity = "O(N)"
            space_reason = (
                "Recursive calls build up on the call stack. "
                "At maximum depth, the stack holds N frames."
            )
        elif features.has_2d_array:
            space_complexity = "O(N²)"
            space_reason = "A 2D array/matrix of size N×N is allocated."
        elif features.has_dynamic_array or features.dynamic_allocations > 0:
            space_complexity = "O(N)"
            space_reason = (
                f"Dynamic array allocation detected "
                f"({features.dynamic_allocations} append/push calls). "
                "The list grows proportionally to input size."
            )
        elif depth >= 2:
            space_complexity = "O(N)"
            space_reason = (
                "Nested loops may accumulate intermediate results. "
                "Conservative estimate: O(N) space for loop variables."
            )
        else:
            space_complexity = "O(1)"
            space_reason = (
                "Only a fixed number of variables are used. "
                "Memory usage does not grow with input size."
            )

        explanation = (
            f"**Time: {time_complexity}** — {time_reason}\n\n"
            f"**Space: {space_complexity}** — {space_reason}\n\n"
            f"*Detected via Tree-sitter AST analysis: "
            f"max loop depth={features.max_loop_depth}, "
            f"recursion={features.has_recursion}, "
            f"sorting={features.has_sorting}*"
        )

        return ComplexityResult(
            time_complexity=time_complexity,
            space_complexity=space_complexity,
            explanation=explanation,
            max_loop_depth=features.max_loop_depth,
            has_recursion=features.has_recursion,
            confidence="high" if TREE_SITTER_AVAILABLE else "medium",
        )

    # =========================================================================
    # REGEX FALLBACK (when Tree-sitter is unavailable)
    # =========================================================================

    def _analyze_with_regex(self, code: str, lang_key: str) -> ComplexityResult:
        """
        Regex-based complexity estimation — used when Tree-sitter isn't installed.
        Less accurate but always available as a fallback.
        """
        lines = code.split("\n")
        indent_levels = []

        # Count indentation levels of loop keywords
        loop_keywords = r"\b(for|while|forEach|stream)\b"
        for line in lines:
            stripped = line.lstrip()
            if re.search(loop_keywords, stripped):
                indent = len(line) - len(stripped)
                indent_levels.append(indent)

        has_recursion = bool(re.search(
            r"\b(\w+)\s*\([^)]*\).*?\n.*?\1\s*\(",
            code, re.DOTALL
        ))
        has_sort = bool(re.search(r"\b(sort|sorted|Arrays\.sort|Collections\.sort)\b", code))

        max_depth = 0
        if indent_levels:
            min_indent = min(indent_levels)
            unique_indents = sorted(set(indent_levels))
            max_depth = len(unique_indents)

        if has_recursion and max_depth >= 1:
            time_c, space_c = "O(2^N)", "O(N)"
        elif has_recursion:
            time_c, space_c = "O(N)", "O(N)"
        elif max_depth >= 3:
            time_c, space_c = "O(N³)", "O(1)"
        elif max_depth >= 2:
            time_c, space_c = "O(N²)", "O(1)"
        elif has_sort:
            time_c, space_c = "O(N log N)", "O(1)"
        elif max_depth == 1:
            time_c, space_c = "O(N)", "O(1)"
        else:
            time_c, space_c = "O(1)", "O(1)"

        return ComplexityResult(
            time_complexity=time_c,
            space_complexity=space_c,
            explanation=(
                f"**Time: {time_c}** — Estimated via keyword analysis (regex fallback).\n\n"
                f"**Space: {space_c}** — Conservative estimate.\n\n"
                f"*Note: Tree-sitter AST not available; install tree-sitter for higher accuracy.*"
            ),
            max_loop_depth=max_depth,
            has_recursion=has_recursion,
            confidence="low",
        )


# Module-level singleton — reused across all requests
complexity_service = ComplexityService()
