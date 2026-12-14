from dotenv import load_dotenv
load_dotenv()  # Must be first — loads API keys before any tool module runs

from .search_tools import (
    search_tool, wikipedia_search, arxiv_search,
    dictionary_lookup, stackoverflow_search
)
from .math_tools import (
    calculator, statistics_calculator,
    percentage_calculator, loan_emi_calculator
)
from .converter_tools import unit_converter, currency_converter
from .dev_tools import (
    python_code_executor, json_formatter,
    base64_tool, hash_generator, regex_tester
)
from .datetime_tools import (
    get_current_datetime, timezone_converter,
    date_calculator, countdown_to_date
)
from .web_tools import webpage_reader, ip_lookup
from .utility_tools import random_generator, password_checker, word_counter

tools = [
    search_tool,
    calculator,
    get_current_datetime,
    wikipedia_search,
    arxiv_search,
    dictionary_lookup,
    stackoverflow_search,
    unit_converter,
    currency_converter,
    statistics_calculator,
    percentage_calculator,
    loan_emi_calculator,
    python_code_executor,
    json_formatter,
    base64_tool,
    hash_generator,
    regex_tester,
    timezone_converter,
    date_calculator,
    countdown_to_date,
    webpage_reader,
    ip_lookup,
    random_generator,
    password_checker,
    word_counter,
]