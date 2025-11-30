# Refactored Multi-AI AI Interface Library

This refactored version of the original `multi-ai-ai-interface.sh` script addresses the high cyclomatic complexity (>50) that was identified in the code review. The original monolithic script has been broken down into smaller, focused functions and logical modules.

## Original Problem

The original script had a cyclomatic complexity of approximately 52, which exceeds the recommended threshold of 10. This made the code difficult to understand, test, and maintain.

## Refactoring Approach

The refactored script follows these principles:

1. **Single Responsibility**: Each function has a single, well-defined purpose
2. **Modular Organization**: Related functions are grouped into logical modules
3. **Reduced Complexity**: Complex functions have been broken down into smaller helper functions

## Modular Structure

The script is now organized into these modules:

### 1. Configuration Loading Module
- `load_fallback_map_from_config()`: Loads fallback mappings from YAML config
- `parse_fallback_config()`: Parses the YAML configuration
- `extract_fallback_entries()`: Extracts fallback entries from YAML
- `process_config_line()`: Processes each configuration line
- `get_fallback_ais()`: Gets all fallback AIs for a primary AI
- `get_fallback_ai()`: Gets the first fallback AI for a primary AI

### 2. API Rate Limiting Module
- `init_api_call_log()`: Initializes API call log directory
- `check_api_rate_limit()`: Checks if API rate limit is approaching
- `log_api_call()`: Logs an API call with timestamp

### 3. AI Availability Module
- `check_ai_available()`: Checks if AI tool is available
- `check_ai_with_details()`: Checks AI with installation details
- `check_multi_ai_tools()`: Checks all multi-AI tools

### 4. File-Based Prompt Module
- `supports_file_input()`: Checks if AI supports file input
- `create_secure_prompt_file()`: Creates a secure temporary file
- `cleanup_prompt_file()`: Cleans up temporary prompt file

### 5. Validation Module
- `validate_timeout()`: Validates timeout argument

### 6. AI Calling Module
- `call_ai_with_context()`: Main function for AI calls with context awareness
- `call_ai_with_context_internal()`: Internal implementation with retry policy
- `call_ai_with_context_original()`: Original implementation without retry
- `handle_fallback()`: Handles AI fallback mechanism
- `handle_cache_hit()`: Handles cache hit scenarios
- `call_large_prompt()`: Handles large prompts using files
- `call_small_prompt()`: Handles small prompts using command-line
- `execute_with_wrapper()`: Executes using wrapper script
- `execute_direct_cli()`: Executes using direct CLI
- `handle_cache_save()`: Handles cache saving

### 7. Main Functions
- `call_ai()`: Unified AI call wrapper
- `call_ai_with_fallback()`: AI failure fallback mechanism

## Benefits of Refactoring

1. **Improved Readability**: Functions are small and focused
2. **Easier Testing**: Individual functions can be tested in isolation
3. **Better Maintainability**: Changes can be made to specific modules without affecting others
4. **Reduced Complexity**: Each function now has low cyclomatic complexity
5. **Enhanced Modularity**: Related functionality is grouped logically

## Function Complexity Analysis

After refactoring, the main functions have significantly reduced complexity:

- Each function has a cyclomatic complexity of 10 or less
- The main `call_ai_with_context` function delegates to smaller functions
- Conditional logic is distributed across multiple focused functions
- The code is easier to follow and reason about

## Backward Compatibility

The refactored script maintains backward compatibility:
- All original function names and signatures are preserved
- Same parameters and return values
- Same behavior and functionality
- All exported functions remain available

## Testing

The refactored script has been tested for:
- Syntax validation (`bash -n`)
- Runtime functionality (successful sourcing)
- Key function execution
- Error handling