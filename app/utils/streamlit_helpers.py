"""
Streamlit-specific utilities and helpers.

Provides common functions for Streamlit UI, caching, and state management.
"""

import streamlit as st
import pandas as pd
from typing import Any, Callable, List, Dict
import logging

logger = logging.getLogger(__name__)


def initialize_session_state(state_defaults: Dict[str, Any]) -> None:
    """
    Initialize session state with default values.
    
    Args:
        state_defaults (Dict[str, Any]): Dictionary of state keys and default values
        
    Example:
        >>> defaults = {
        ...     "portfolio_df": None,
        ...     "selected_symbol": "TCS",
        ...     "show_details": False
        ... }
        >>> initialize_session_state(defaults)
    """
    for key, value in state_defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
            logger.debug(f"Initialized session state: {key} = {value}")


def get_session_value(key: str, default: Any = None) -> Any:
    """
    Safely get value from session state.
    
    Args:
        key (str): Session state key
        default (Any): Default value if key not found
        
    Returns:
        Any: Value from session state or default
        
    Example:
        >>> portfolio = get_session_value("portfolio_df")
    """
    return st.session_state.get(key, default)


def set_session_value(key: str, value: Any) -> None:
    """
    Safely set value in session state.
    
    Args:
        key (str): Session state key
        value (Any): Value to set
        
    Example:
        >>> set_session_value("selected_symbol", "INFY")
    """
    st.session_state[key] = value
    logger.debug(f"Updated session state: {key}")


def show_error_message(error: Exception, title: str = "Error") -> None:
    """
    Display error message in Streamlit UI.
    
    Args:
        error (Exception): Exception object
        title (str): Error title to display
        
    Example:
        >>> try:
        ...     process_data()
        ... except Exception as e:
        ...     show_error_message(e, "Data Processing Failed")
    """
    error_msg = f"{title}: {str(error)}"
    logger.error(error_msg)
    st.error(error_msg)


def show_success_message(message: str) -> None:
    """
    Display success message in Streamlit UI.
    
    Args:
        message (str): Success message
        
    Example:
        >>> show_success_message("Portfolio data loaded successfully!")
    """
    logger.info(message)
    st.success(message)


def show_warning_message(message: str) -> None:
    """
    Display warning message in Streamlit UI.
    
    Args:
        message (str): Warning message
    """
    logger.warning(message)
    st.warning(message)


def show_info_message(message: str) -> None:
    """
    Display info message in Streamlit UI.
    
    Args:
        message (str): Info message
    """
    logger.info(message)
    st.info(message)


def create_metric_columns(
    metrics: Dict[str, Dict[str, Any]],
    columns: int = 3
) -> None:
    """
    Create metric columns for dashboard display.
    
    Args:
        metrics (Dict[str, Dict[str, Any]]): Dictionary of metrics
            Each metric should have 'value' and optionally 'delta' and 'color'
        columns (int): Number of columns to create
        
    Example:
        >>> metrics = {
        ...     "Total Value": {"value": "₹ 5,00,000", "delta": "+5%"},
        ...     "Gain/Loss": {"value": "₹ 50,000", "delta": "+10%"},
        ...     "Win Rate": {"value": "65%"}
        ... }
        >>> create_metric_columns(metrics, columns=3)
    """
    cols = st.columns(columns)
    
    for idx, (metric_name, metric_data) in enumerate(metrics.items()):
        col_idx = idx % columns
        with cols[col_idx]:
            value = metric_data.get("value")
            delta = metric_data.get("delta")
            
            st.metric(label=metric_name, value=value, delta=delta)


def create_filter_sidebar() -> Dict[str, Any]:
    """
    Create standard filter sidebar for portfolio analysis.
    
    Returns:
        Dict[str, Any]: Dictionary of selected filter values
        
    Example:
        >>> filters = create_filter_sidebar()
        >>> df_filtered = df[df['Symbol'].isin(filters['symbols'])]
    """
    with st.sidebar:
        st.header("Filters")
        
        filters = {
            "date_range": st.date_input(
                "Select Date Range",
                value=(pd.Timestamp("2024-01-01"), pd.Timestamp.today())
            ),
            "symbols": st.multiselect(
                "Select Symbols",
                options=["TCS", "INFY", "HDFC", "ICICI"],
                default=["TCS"]
            ),
            "transaction_type": st.selectbox(
                "Transaction Type",
                options=["All", "BUY", "SELL"]
            ),
            "sort_by": st.selectbox(
                "Sort By",
                options=["Date", "Symbol", "Amount"]
            )
        }
        
        return filters


def create_dataframe_display(
    df: pd.DataFrame,
    title: str = None,
    use_container_width: bool = True,
    height: int = 400,
    hide_index: bool = True
) -> None:
    """
    Display DataFrame with Streamlit data editor.
    
    Args:
        df (pd.DataFrame): DataFrame to display
        title (str): Title for the display
        use_container_width (bool): Use full container width
        height (int): Height in pixels
        hide_index (bool): Hide index column
        
    Example:
        >>> create_dataframe_display(portfolio_df, "Portfolio Holdings")
    """
    if title:
        st.subheader(title)
    
    st.dataframe(
        df,
        use_container_width=use_container_width,
        height=height,
        hide_index=hide_index
    )


def show_loading_spinner(message: str = "Processing...") -> Any:
    """
    Context manager for loading spinner.
    
    Args:
        message (str): Message to display during loading
        
    Example:
        >>> with show_loading_spinner("Loading portfolio data..."):
        ...     df = load_data()
    """
    return st.spinner(message)


def create_tabs(tab_names: List[str]) -> List[Any]:
    """
    Create tabs for organizing content.
    
    Args:
        tab_names (List[str]): Names of tabs to create
        
    Returns:
        List[Any]: List of tab objects
        
    Example:
        >>> tab1, tab2, tab3 = create_tabs(["Overview", "Analysis", "Reports"])
        >>> with tab1:
        ...     st.write("Overview content")
    """
    return st.tabs(tab_names)


def download_dataframe_as_csv(
    df: pd.DataFrame,
    filename: str = "data.csv"
) -> None:
    """
    Add download button for DataFrame as CSV.
    
    Args:
        df (pd.DataFrame): DataFrame to download
        filename (str): Name of file to download
        
    Example:
        >>> download_dataframe_as_csv(portfolio_df, "portfolio.csv")
    """
    csv = df.to_csv(index=False)
    st.download_button(
        label="📥 Download as CSV",
        data=csv,
        file_name=filename,
        mime="text/csv"
    )


def create_two_column_layout(
    left_content: Callable,
    right_content: Callable,
    ratio: Tuple[int, int] = (1, 1)
) -> None:
    """
    Create two-column layout with callbacks.
    
    Args:
        left_content (Callable): Function to render left column
        right_content (Callable): Function to render right column
        ratio (Tuple[int, int]): Column width ratio
        
    Example:
        >>> def left_panel():
        ...     st.write("Left content")
        >>> def right_panel():
        ...     st.write("Right content")
        >>> create_two_column_layout(left_panel, right_panel, ratio=(2, 1))
    """
    col1, col2 = st.columns(ratio)
    
    with col1:
        left_content()
    
    with col2:
        right_content()


def show_expander_section(
    title: str,
    content: Callable,
    expanded: bool = False
) -> None:
    """
    Create expandable section.
    
    Args:
        title (str): Title of expandable section
        content (Callable): Function to render content
        expanded (bool): Initially expanded or not
        
    Example:
        >>> def show_details():
        ...     st.write("Detailed information here")
        >>> show_expander_section("View Details", show_details)
    """
    with st.expander(title, expanded=expanded):
        content()


def create_progress_bar(current: int, total: int, label: str = "") -> None:
    """
    Display progress bar.
    
    Args:
        current (int): Current progress
        total (int): Total items
        label (str): Progress label
        
    Example:
        >>> create_progress_bar(5, 10, "Processing records")
    """
    progress = current / total
    st.progress(progress, text=f"{label} {current}/{total}")


def reset_session_state() -> None:
    """
    Reset all session state to defaults.
    
    Example:
        >>> if st.button("Reset"):
        ...     reset_session_state()
    """
    for key in st.session_state.keys():
        del st.session_state[key]
    st.rerun()
