import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import requests
import pandas as pd
from src.config import DashboardConfig
from src.jenkins_api import trigger_builds_by_substring

# Custom CSS for modern styling
def load_custom_css():
    st.markdown("""
    <style>
    /* Modern Color Palette - Clean White-Black-Grey Theme with Better Contrast */
    :root {
        --primary-color: #000000;
        --primary-dark: #000000;
        --secondary-color: #1f2937;
        --accent-color: #3b82f6;
        --success-color: #059669;
        --warning-color: #d97706;
        --error-color: #dc2626;
        --background-light: #f3f4f6;
        --background-dark: #1f2937;
        --text-primary: #000000;
        --text-secondary: #374151;
        --border-color: #d1d5db;
        --card-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
    }
    
    /* Global Styles */
    .main {
        background: #1f2937;
        min-height: 100vh;
    }
    
    .stApp {
        background: #1f2937;
    }
    
    /* Modern Header */
    .modern-header {
        padding: 1rem 2rem;
        margin: 0.5rem 0;
    }
    
    .modern-header h1 {
        color: #ffffff;
        font-size: 3.5rem;
        font-weight: 800;
        margin: 0;
        text-align: center;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
    }
    
    .modern-header p {
        color: #e5e7eb;
        text-align: center;
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
    }
    
    /* Modern Navigation */
    .nav-container {
        margin: 1rem 0;
    }
    
    /* Simple Section Headers */
    .section-header {
        color: #ffffff;
        font-size: 1.6rem;
        font-weight: 600;
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #ffffff;
    }
    
    .section-header h2 {
        margin: 0;
        color: #ffffff;
        font-size: 1.6rem;
        font-weight: 600;
    }
    
    .section-header p {
        color: #e5e7eb;
        margin: 0.5rem 0 0 0;
        font-size: 1rem;
        font-weight: 400;
    }
    
    /* Enhanced Sidebar */
    .sidebar .sidebar-content {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem;
        box-shadow: var(--card-shadow);
        border: 1px solid var(--border-color);
    }
    
    /* Custom Metric Styling - Fixed for better visibility */
    .stMetric {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid var(--border-color);
        box-shadow: var(--card-shadow);
    }
    
    .stMetric > div {
        color: #000000 !important;
    }
    
    .stMetric label {
        color: #000000 !important;
        font-weight: 600 !important;
    }
    
    .stMetric [data-testid="metric-container"] {
        color: #000000 !important;
    }
    
    /* Enhanced Charts */
    .chart-container {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: var(--card-shadow);
        border: 1px solid var(--border-color);
    }
    
    /* Status Badges */
    .status-badge {
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .status-success {
        background: rgba(5, 150, 105, 0.1);
        color: var(--success-color);
        border: 1px solid rgba(5, 150, 105, 0.2);
    }
    
    .status-failure {
        background: rgba(220, 38, 38, 0.1);
        color: var(--error-color);
        border: 1px solid rgba(220, 38, 38, 0.2);
    }
    
    .status-unstable {
        background: rgba(217, 119, 6, 0.1);
        color: var(--warning-color);
        border: 1px solid rgba(217, 119, 6, 0.2);
    }
    
    /* Loading Animation */
    .loading-spinner {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid rgba(0, 0, 0, 0.1);
        border-radius: 50%;
        border-top-color: var(--accent-color);
        animation: spin 1s ease-in-out infinite;
    }
    
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .modern-header h1 {
            font-size: 2rem;
        }
        
        .section-header {
            font-size: 1.5rem;
        }
    }
    
    /* Enhanced Tab Navigation - Main and Sub Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        margin-bottom: 1rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: white;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        border: 1px solid var(--border-color);
        color: #000000 !important;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.2s ease;
        min-width: 120px;
        text-align: center;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #f9fafb;
        color: #000000 !important;
        transform: translateY(-1px);
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background-color: #1f2937;
        color: white !important;
        border-color: #1f2937;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
        transform: translateY(-2px);
    }
    
    /* Main Navigation Tabs - Larger and more prominent */
    .stTabs:first-of-type [data-baseweb="tab"] {
        padding: 1rem 2rem;
        font-size: 1.1rem;
        font-weight: 700;
        min-width: 160px;
        background: linear-gradient(135deg, #ffffff 0%, #f9fafb 100%);
    }
    
    .stTabs:first-of-type [data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #1f2937 0%, #374151 100%);
        color: white !important;
        border: 2px solid #ffffff;
    }
}
    
    .stTabs [data-baseweb="tab"] span {
        color: inherit !important;
    }
    
    /* Fix radio button text visibility */
    .stRadio > label {
        color: #000000 !important;
        font-weight: 500 !important;
    }
    
    .stRadio > div > div > div > label {
        color: #000000 !important;
        font-weight: 500 !important;
    }
    
    /* Fix any other text elements that might be light */
    .stMarkdown, .stText {
        color: #ffffff !important;
    }
    
    .stMarkdown p, .stText p {
        color: #e5e7eb !important;
    }
    
    /* Make bullet points and lists more visible */
    .stMarkdown ul, .stMarkdown ol {
        color: #e5e7eb !important;
    }
    
    .stMarkdown li {
        color: #e5e7eb !important;
    }
    
    /* Settings Expander Styling */
    .streamlit-expanderHeader {
        background-color: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 8px !important;
        color: #ffffff !important;
        font-weight: 500 !important;
        padding: 0.5rem 1rem !important;
    }
    
    .streamlit-expanderHeader:hover {
        background-color: rgba(255, 255, 255, 0.15) !important;
        border-color: rgba(255, 255, 255, 0.3) !important;
    }
    
    .streamlit-expanderContent {
        background-color: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 8px !important;
        margin-top: 0.5rem !important;
        padding: 1rem !important;
    }
    
    /* Disabled button styling */
    .stButton > button:disabled {
        background-color: #6b7280 !important;
        color: #9ca3af !important;
        cursor: not-allowed !important;
    }
    </style>
    """, unsafe_allow_html=True)


def render_ui(df):
    # Load custom CSS
    load_custom_css()
    
    # Modern header with gradient background - Single title only
    from src.config import DashboardConfig
    
    st.markdown(f"""
    <div class="modern-header">
        <h1>🚀 {DashboardConfig.DASHBOARD_TITLE}</h1>
        <p style="color: #ffffff;">Comprehensive CI/CD Pipeline Analytics & Monitoring</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create tab layout with sync button
    tab_col, sync_col = st.columns([0.95, 0.05])
    
    with tab_col:
        # Use tabs for main navigation with enhanced styling
        main_tab1, main_tab2, main_tab3, main_tab4 = st.tabs([
            "📊 Overview", 
            "🧹 Cleanup Insights", 
            "📈 Analytics",
            "🧪 QA Dashboard"
        ])
    
    with sync_col:
        # Data sync button - small and subtle
        sync_clicked = st.button("🔄", key="data_sync", help="Sync Data from Jenkins", use_container_width=True)
        if sync_clicked:
            st.session_state.show_sync_modal = True
            st.rerun()
    
    # Data sync modal appears below the tabs (full width)
    if st.session_state.get('show_sync_modal', False):
        st.markdown("---")
        st.markdown("### 🔄 Data Synchronization")
        
        # Show current data status
        if hasattr(st.session_state, 'jobs_count') and hasattr(st.session_state, 'last_sync_time'):
            st.info(f"📊 **Current Data**: {st.session_state.jobs_count} jobs loaded • Last updated: {st.session_state.last_sync_time}")
        
        # Warning message
        st.warning("⚠️ **Data Sync Warning**: This will fetch fresh data from Jenkins and may take some time. Only use when you need the latest information.")
        
        # Confirmation checkbox
        sync_confirmed = st.checkbox("I understand and want to sync data from Jenkins")
        
        # Sync button (only enabled if confirmed)
        refresh_button = st.button(
            "🔄 Sync Latest Data from Jenkins", 
            disabled=not sync_confirmed,
            use_container_width=True
        )
        
        if refresh_button:
            st.info("🔄 Syncing data from Jenkins...")
            # Trigger data refresh by setting session state
            st.session_state.refresh_data = True
            st.session_state.show_sync_modal = False
            st.rerun()
        
        # Close button
        if st.button("❌ Close", use_container_width=True):
            st.session_state.show_sync_modal = False
            st.rerun()
        
        st.markdown("---")
    
    with main_tab1:
        render_dashboard_tab(df)
    
    with main_tab2:
        render_cleanup_tab(df)
    
    with main_tab3:
        render_analytics_tab(df)
    
    with main_tab4:
        render_qa_dashboard_tab(df)


def render_dashboard_tab(df):
    """Render the main dashboard with modern styling and enhanced visualizations"""
    
    # Define total_items at the beginning
    total_items = len(df)
    
    # Action bar to trigger builds for matching jobs
    with st.expander("🚀 Actions", expanded=False):
        col_a1, col_a2 = st.columns([0.7, 0.3])
        with col_a1:
            st.caption("Trigger builds for all pipelines whose name contains a substring (case-insensitive)")
        with col_a2:
            if st.button("Run all 'nform' pipelines", use_container_width=True):
                with st.spinner("Triggering jobs with 'nform' in the name..."):
                    triggered, failures = trigger_builds_by_substring(df, "nform")
                if triggered > 0:
                    st.success(f"Triggered {triggered} pipelines containing 'nform'.")
                else:
                    st.warning("No matching pipelines found to trigger.")
                if failures:
                    st.error(f"Failed to trigger: {', '.join(failures)}")

    # Horizontal Filter Bar - moved from sidebar to main content
    st.markdown("""
    <div class="section-header">
        <h2>🔍 Search & Filters</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Filter controls in horizontal layout - adjusted widths for better folder names
    col1, col2, col3 = st.columns([1.5, 2, 1])
    
    with col1:
        # Smart search with autocomplete suggestions
        search_term = st.text_input(
            "🔎 Quick Search",
            placeholder="Search by job name, folder, or status...",
            help="Type to search across all fields"
        )
    
    with col2:
        # Simple dropdown for folder filter
        unique_folders = sorted(df["folder"].unique())
        folder_filter_multiselect = st.multiselect(
            "📁 Folders",
            options=unique_folders,
            default=[],  # No default selection - show all folders
            help="Select specific folders to include (leave empty to show all)"
        )
    
    with col3:
        # Simple dropdown for status filter
        unique_statuses = sorted(df["last_build_status"].unique())
        status_filter_multiselect = st.multiselect(
            "🎯 Status",
            options=unique_statuses,
            default=[],  # No default selection - show all statuses
            help="Select specific statuses to include (leave empty to show all)"
        )
    
    # Advanced search options in an expander
    with st.expander("🔧 Advanced Search Options", expanded=False):
        adv_col1, adv_col2, adv_col3 = st.columns(3)
        with adv_col1:
            name_filter = st.text_input("Filter by Name (exact match)")
        with adv_col2:
            folder_filter = st.text_input("Filter by Folder (exact match)")
        with adv_col3:
            status_filter = st.selectbox("Filter by Status", ["All"] + sorted(df["last_build_status"].unique().tolist()))
    
    # Apply filters
    filtered_df = apply_filters(df, search_term, name_filter, folder_filter, status_filter, 
                               folder_filter_multiselect, status_filter_multiselect, [])
    
    # Enhanced visualizations with modern styling (showing filtered data)
    render_enhanced_visualizations(filtered_df, len(filtered_df), total_items)
    
    # Enhanced data display with integrated pagination
    render_enhanced_data_table(filtered_df, len(filtered_df))


def apply_filters(df, search_term, name_filter, folder_filter, status_filter, 
                 folder_filter_multiselect, status_filter_multiselect, type_filter):
    """Apply all filters to the dataframe"""
    filtered_df = df.copy()
    
    # Quick search across all fields
    if search_term:
        search_mask = (
            filtered_df["name"].str.contains(search_term, case=False, na=False) |
            filtered_df["folder"].str.contains(search_term, case=False, na=False) |
            filtered_df["last_build_status"].str.contains(search_term, case=False, na=False) |
            filtered_df["type"].str.contains(search_term, case=False, na=False)
        )
        filtered_df = filtered_df[search_mask]
    
    # Advanced filters
    if name_filter:
        filtered_df = filtered_df[filtered_df["name"].str.contains(name_filter, case=False, na=False)]
    if folder_filter:
        filtered_df = filtered_df[filtered_df["folder"].str.contains(folder_filter, case=False, na=False)]
    if status_filter and status_filter != "All":
        filtered_df = filtered_df[filtered_df["last_build_status"] == status_filter]
    
    # Multi-select filters (only apply if selections are made)
    if folder_filter_multiselect:
        filtered_df = filtered_df[filtered_df["folder"].isin(folder_filter_multiselect)]
    if status_filter_multiselect:
        filtered_df = filtered_df[filtered_df["last_build_status"].isin(status_filter_multiselect)]
    
    return filtered_df


def render_enhanced_visualizations(df, total_filtered_items, total_items):
    """Render enhanced visualizations with modern styling and better charts"""
    if not df.empty:
        # Simple header without card
        st.markdown("""
        <div class="section-header">
            <h2>🎯 Key Performance Indicators</h2>
        </div>
        """, unsafe_allow_html=True)
        
        # KPI Cards with equal size and center alignment
        col1, col2, col3, col4 = st.columns(4)
        
        # Custom CSS for equal-sized KPI cards
        st.markdown("""
        <style>
        .stMetric {
            text-align: center !important;
            height: 120px !important;
            display: flex !important;
            flex-direction: column !important;
            justify-content: center !important;
            align-items: center !important;
        }
        .stMetric > div {
            text-align: center !important;
        }
        .stMetric label {
            text-align: center !important;
            justify-content: center !important;
        }
        </style>
        """, unsafe_allow_html=True)
        
        with col1:
            success_count = len(df[df["last_build_status"] == "SUCCESS"])
            success_rate = (success_count / len(df)) * 100 if len(df) > 0 else 0
            st.metric(
                "✅ Success Rate", 
                f"{success_rate:.1f}%", 
                f"{success_count} jobs",
                delta_color="normal"
            )
        
        with col2:
            failure_count = len(df[df["last_build_status"] == "FAILURE"])
            failure_rate = (failure_count / len(df)) * 100 if len(df) > 0 else 0
            st.metric(
                "❌ Failure Rate", 
                f"{failure_rate:.1f}%", 
                f"{failure_count} jobs",
                delta_color="inverse"
            )
        
        with col3:
            inactive_count = len(df[df["days_since_last_build"].notna() & (df["days_since_last_build"] > DashboardConfig.INACTIVE_JOB_THRESHOLD_DAYS)]) if "days_since_last_build" in df.columns else 0
            st.metric(
                "⏰ Inactive Jobs", 
                inactive_count, 
                f">{DashboardConfig.INACTIVE_JOB_THRESHOLD_DAYS} days",
                delta_color="normal"
            )
        
        with col4:
            # Dynamic Total Jobs card - shows filtered vs total
            if total_filtered_items == total_items:
                # No filters applied - show total jobs
                st.metric(
                    "📊 Total Jobs", 
                    total_items,
                    "All jobs",
                    delta_color="normal"
                )
            else:
                # Filters applied - show filtered/total format
                st.metric(
                    "📊 Total Jobs", 
                    f"{total_filtered_items}/{total_items}",
                    "Filtered jobs",
                    delta_color="normal"
                )
        

        
        # Enhanced pie chart with modern styling
        st.markdown("""
        <div class="section-header">
            <h2>📈 Build Status Distribution</h2>
        </div>
        """, unsafe_allow_html=True)
        
        status_counts = df["last_build_status"].value_counts()
        
        # Create enhanced pie chart with custom colors
        fig = go.Figure(data=[go.Pie(
            labels=status_counts.index,
            values=status_counts.values,
            hole=0.4,
            marker_colors=['#059669', '#dc2626', '#d97706', '#3b82f6', '#8b5cf6'],
            textinfo='label+percent',
            textfont_size=14,
            hoverinfo='label+value+percent'
        )])
        
        fig.update_layout(
            title="Build Status Distribution",
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),
            height=400,
            margin=dict(t=50, b=50, l=50, r=50)
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Enhanced build status trend analysis
        st.markdown("""
        <div class="section-header">
            <h2>📈 Build Status Analysis</h2>
        </div>
        """, unsafe_allow_html=True)
        
        # Calculate build status distribution with percentages
        status_counts = df["last_build_status"].value_counts()
        total_jobs = len(df)
        status_percentages = (status_counts / total_jobs * 100).round(1)
        
        # Create a more informative status chart
        fig = go.Figure(data=[go.Bar(
            x=status_counts.index,
            y=status_counts.values,
            text=[f"{count}<br>({pct}%)" for count, pct in zip(status_counts.values, status_percentages)],
            textposition='auto',
            marker_color=['#10b981', '#ef4444', '#f59e0b', '#8b5cf6', '#06b6d4'],
            marker_line_color='rgba(0,0,0,0.1)',
            marker_line_width=1,
            opacity=0.8
        )])
        
        fig.update_layout(
            title="Build Status Distribution with Percentages",
            xaxis_title="Build Status",
            yaxis_title="Number of Jobs",
            height=400,
            margin=dict(t=50, b=50, l=50, r=50),
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data matches the current filters.")


def render_enhanced_data_table(df, total_filtered_items):
    """Render enhanced data table with modern styling and integrated pagination"""
    # Enhanced pagination controls with modern styling
    total_pages = (total_filtered_items + DashboardConfig.ITEMS_PER_PAGE_DEFAULT - 1) // DashboardConfig.ITEMS_PER_PAGE_DEFAULT
    
    if total_pages > 1:
        current_page = 1
    else:
        current_page = 1
    
    start_idx = (current_page - 1) * DashboardConfig.ITEMS_PER_PAGE_DEFAULT
    end_idx = start_idx + DashboardConfig.ITEMS_PER_PAGE_DEFAULT
    paginated_df = df.iloc[start_idx:end_idx]
    
    # Summary info with modern styling
    start_item = (current_page - 1) * DashboardConfig.ITEMS_PER_PAGE_DEFAULT + 1
    end_item = min(current_page * DashboardConfig.ITEMS_PER_PAGE_DEFAULT, total_filtered_items)
    
    if not paginated_df.empty:
        # Enhanced dataframe with modern styling
        st.markdown("""
        <div class="section-header">
            <h2>📊 Jobs Data</h2>
        </div>
        """, unsafe_allow_html=True)
        
        # Items per page and page controls side by side
        col1, col2, col3, col4 = st.columns([0.2, 0.15, 0.1, 0.55])
        with col1:
            items_per_page = st.selectbox("📄 Items per page", [25, 50, 100, 200], 
                                        index=[25, 50, 100, 200].index(DashboardConfig.ITEMS_PER_PAGE_DEFAULT))
        
        # Page changing controls (only show if multiple pages)
        if total_pages > 1:
            with col2:
                current_page = st.selectbox(f"📄 Page", range(1, total_pages + 1), index=0)
            with col3:
                st.write(f"of {total_pages}")
            with col4:
                st.write("")  # Empty space for balance
        else:
            with col2:
                st.write("")  # Empty space when no pagination needed
            with col3:
                st.write("")
            with col4:
                st.write("")
        
        # Recalculate pagination after page selection
        start_idx = (current_page - 1) * items_per_page
        end_idx = start_idx + items_per_page
        paginated_df = df.iloc[start_idx:end_idx]
        start_item = (current_page - 1) * items_per_page + 1
        end_item = min(current_page * items_per_page, total_filtered_items)
        
        st.info(f"Showing {start_item}-{end_item} of {total_filtered_items} jobs")
        
        # Select only the columns we want to display
        display_columns = [
            "name", "folder", "last_build_status", "success_rate",
            "days_since_last_build", "total_builds", "url"
        ]
        
        # Filter dataframe to only show selected columns
        display_df = paginated_df[display_columns].copy()
        
        # Enhanced dataframe with cleaner columns and modern styling
        st.dataframe(
            display_df,
            column_config={
                "url": st.column_config.LinkColumn("🔗 Job URL"),
                "last_build_status": st.column_config.SelectboxColumn(
                    "🎯 Status",
                    options=sorted(df["last_build_status"].unique()),
                    required=True
                ),
                "success_rate": st.column_config.NumberColumn(
                    "📊 Success Rate",
                    format="%.1f%%",
                    help="Percentage of successful builds",
                    min_value=0,
                    max_value=100
                ),
                "days_since_last_build": st.column_config.NumberColumn(
                    "📅 Days Since Last Build",
                    format="%d days",
                    help="Number of days since the last build"
                ),
                "total_builds": st.column_config.NumberColumn(
                    "🔢 Total Builds",
                    format="%d",
                    help="Total number of builds for this job"
                ),
            },
            use_container_width=True,
            hide_index=True
        )
    else:
        st.warning("No jobs found matching the current filters.")


def render_cleanup_tab(df):
    """Render the cleanup insights tab with modern styling and enhanced organization"""
    # Create sub-tabs with modern styling
    cleanup_tab1, cleanup_tab2, cleanup_tab3, cleanup_tab4 = st.tabs([
        "📊 Summary", 
        "🧪 Test Jobs", 
        "⏰ Inactive Jobs", 
        "🚫 Disabled Jobs"
    ])
    
    with cleanup_tab1:
        render_cleanup_summary(df)
    
    with cleanup_tab2:
        render_test_jobs_section(df)
    
    with cleanup_tab3:
        render_inactive_jobs_section(df)
    
    with cleanup_tab4:
        render_disabled_jobs_section(df)


def render_test_jobs_section(df):
    st.markdown("""
    <div class="section-header">
        <h2>🧪 Test Jobs</h2>
        <p>Jobs that appear to be test/demo/temporary pipelines</p>
    </div>
    """, unsafe_allow_html=True)
    
    test_jobs = df[df["is_test_job"] == True].copy()
    
    if not test_jobs.empty:
        st.info(f"Found {len(test_jobs)} potential test jobs")
        
        # Add search for test jobs
        test_search = st.text_input("🔍 Search test jobs...", placeholder="Filter test jobs by name or folder")
        if test_search:
            test_jobs = test_jobs[
                test_jobs["name"].str.contains(test_search, case=False, na=False) |
                test_jobs["folder"].str.contains(test_search, case=False, na=False)
            ]
            st.info(f"Showing {len(test_jobs)} test jobs matching '{test_search}'")
        
        # Add recommendations
        test_jobs["recommendation"] = test_jobs.apply(
            lambda row: get_test_job_recommendation(row), axis=1
        )
        
        st.dataframe(
            test_jobs[["name", "folder", "last_build_status", "days_since_last_build", "total_builds", "recommendation", "url"]],
            column_config={
                "url": st.column_config.LinkColumn("Job URL"),
                "days_since_last_build": st.column_config.NumberColumn("Days Since Last Build", format="%d"),
                "total_builds": st.column_config.NumberColumn("Total Builds", format="%d"),
            },
            use_container_width=True,
        )
    else:
        st.success("No test jobs found! 🎉")


def render_inactive_jobs_section(df):
    st.markdown(f"""
    <div class="section-header">
        <h2>⏰ Inactive Jobs</h2>
        <p>Jobs that haven't been triggered for {DashboardConfig.INACTIVE_JOB_THRESHOLD_DAYS}+ days</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Filter for jobs with last build more than threshold days ago
    inactive_jobs = df[
        (df["days_since_last_build"] > DashboardConfig.INACTIVE_JOB_THRESHOLD_DAYS) & 
        (df["days_since_last_build"].notna())
    ].copy()
    
    if not inactive_jobs.empty:
        st.info(f"Found {len(inactive_jobs)} inactive jobs")
        
        # Add search for inactive jobs
        inactive_search = st.text_input("🔍 Search inactive jobs...", placeholder="Filter inactive jobs by name or folder")
        if inactive_search:
            inactive_jobs = inactive_jobs[
                inactive_jobs["name"].str.contains(inactive_search, case=False, na=False) |
                inactive_jobs["folder"].str.contains(inactive_search, case=False, na=False)
            ]
            st.info(f"Showing {len(inactive_jobs)} inactive jobs matching '{inactive_search}'")
        
        # Add recommendations
        inactive_jobs["recommendation"] = inactive_jobs.apply(
            lambda row: get_inactive_job_recommendation(row), axis=1
        )
        
        # Sort by days since last build (most inactive first)
        inactive_jobs = inactive_jobs.sort_values("days_since_last_build", ascending=False)
        
        st.dataframe(
            inactive_jobs[["name", "folder", "last_build_status", "days_since_last_build", "total_builds", "recommendation", "url"]],
            column_config={
                "url": st.column_config.LinkColumn("Job URL"),
                "days_since_last_build": st.column_config.NumberColumn("Days Since Last Build", format="%d"),
                "total_builds": st.column_config.NumberColumn("Total Builds", format="%d"),
            },
            use_container_width=True,
        )
    else:
        st.success("No inactive jobs found! 🎉")


def render_disabled_jobs_section(df):
    st.markdown("""
    <div class="section-header">
        <h2>🚫 Disabled Jobs</h2>
        <p>Jobs that are currently disabled</p>
    </div>
    """, unsafe_allow_html=True)
    
    disabled_jobs = df[df["is_disabled"] == True].copy()
    
    if not disabled_jobs.empty:
        st.info(f"Found {len(disabled_jobs)} disabled jobs")
        
        # Add search for disabled jobs
        disabled_search = st.text_input("🔍 Search disabled jobs...", placeholder="Filter disabled jobs by name or folder")
        if disabled_search:
            disabled_jobs = disabled_jobs[
                disabled_jobs["name"].str.contains(disabled_search, case=False, na=False) |
                disabled_jobs["folder"].str.contains(disabled_search, case=False, na=False)
            ]
            st.info(f"Showing {len(disabled_jobs)} disabled jobs matching '{disabled_search}'")
        
        # Add recommendations
        disabled_jobs["recommendation"] = disabled_jobs.apply(
            lambda row: get_disabled_job_recommendation(row), axis=1
        )
        
        st.dataframe(
            disabled_jobs[["name", "folder", "last_build_status", "days_since_last_build", "total_builds", "recommendation", "url"]],
            column_config={
                "url": st.column_config.LinkColumn("Job URL"),
                "days_since_last_build": st.column_config.NumberColumn("Days Since Last Build", format="%d"),
                "total_builds": st.column_config.NumberColumn("Total Builds", format="%d"),
            },
            use_container_width=True,
        )
    else:
        st.success("No disabled jobs found! 🎉")


def render_cleanup_summary(df):
    """Render cleanup summary with modern styling and enhanced insights"""
    
    # Calculate cleanup metrics
    test_jobs = df[df["is_test_job"] == True]
    inactive_jobs = df[df["days_since_last_build"].notna() & (df["days_since_last_build"] > DashboardConfig.INACTIVE_JOB_THRESHOLD_DAYS)] if "days_since_last_build" in df.columns else pd.DataFrame()
    disabled_jobs = df[df["is_disabled"] == True] if "is_disabled" in df.columns else pd.DataFrame()
    
    # Enhanced KPI cards for cleanup summary
    st.markdown("""
    <div class="section-header">
        <h2>🎯 Cleanup Metrics</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Custom CSS for equal-sized KPI cards
    st.markdown("""
    <style>
    .stMetric {
        text-align: center !important;
        height: 120px !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        align-items: center !important;
    }
    .stMetric > div {
        text-align: center !important;
    }
    .stMetric label {
        text-align: center !important;
        justify-content: center !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "🧪 Test Jobs", 
            len(test_jobs),
            f"{len(test_jobs)/len(df)*100:.1f}% of total",
            delta_color="normal"
        )
    
    with col2:
        st.metric(
            "⏰ Inactive Jobs", 
            len(inactive_jobs),
            f">{DashboardConfig.INACTIVE_JOB_THRESHOLD_DAYS} days old",
            delta_color="inverse"
        )
    
    with col3:
        st.metric(
            "🚫 Disabled Jobs", 
            len(disabled_jobs),
            f"{len(disabled_jobs)/len(df)*100:.1f}% of total",
            delta_color="inverse"
        )
    
    with col4:
        total_cleanup_candidates = len(test_jobs) + len(inactive_jobs) + len(disabled_jobs)
        st.metric(
            "📋 Total Candidates", 
            total_cleanup_candidates,
            f"{total_cleanup_candidates/len(df)*100:.1f}% of total",
            delta_color="inverse"
        )
    
    # Cleanup recommendations with modern styling
    st.markdown("""
    <div class="section-header">
        <h2>💡 Cleanup Recommendations</h2>
    </div>
    """, unsafe_allow_html=True)
    
    recommendations = []
    
    if len(test_jobs) > len(df) * 0.1:
        recommendations.append("⚠️ **High number of test jobs** - Consider reviewing and removing outdated test jobs")
    elif len(test_jobs) > 0:
        recommendations.append("✅ **Test jobs under control** - Current test job count is manageable")
    
    if len(inactive_jobs) > len(df) * 0.2:
        recommendations.append("⚠️ **Many inactive jobs** - Consider archiving or removing jobs inactive for >60 days")
    elif len(inactive_jobs) > 0:
        recommendations.append("✅ **Inactive jobs manageable** - Consider reviewing long-inactive jobs")
    
    if len(disabled_jobs) > len(df) * 0.05:
        recommendations.append("⚠️ **Several disabled jobs** - Review disabled jobs and remove if no longer needed")
    elif len(disabled_jobs) > 0:
        recommendations.append("✅ **Disabled jobs under control** - Current disabled job count is acceptable")
    
    if not recommendations:
        recommendations.append("🎉 **Excellent pipeline hygiene!** - Your Jenkins instance is well-maintained")
    
    for rec in recommendations:
        st.markdown(f"• {rec}")
    
    # Cleanup progress visualization
    st.markdown("""
    <div class="section-header">
        <h2>📊 Cleanup Progress</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Create cleanup progress chart
    categories = ['Test Jobs', 'Inactive Jobs', 'Disabled Jobs', 'Active Jobs']
    values = [len(test_jobs), len(inactive_jobs), len(disabled_jobs), 
              len(df) - len(test_jobs) - len(inactive_jobs) - len(disabled_jobs)]
    colors = ['#f59e0b', '#ef4444', '#8b5cf6', '#10b981']
    
    fig = go.Figure(data=[go.Bar(
        x=categories,
        y=values,
        marker_color=colors,
        marker_line_color='rgba(0,0,0,0.1)',
        marker_line_width=1,
        opacity=0.8
    )])
    
    fig.update_layout(
        title="Job Distribution by Cleanup Category",
        xaxis_title="Job Category",
        yaxis_title="Number of Jobs",
        height=400,
        margin=dict(t=50, b=50, l=50, r=50),
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)


def get_test_job_recommendation(row):
    """Generate recommendation for test jobs based on their characteristics"""
    if pd.notna(row["days_since_last_build"]) and row["days_since_last_build"] > 30:
        return "🔄 Consider removing - inactive test job"
    elif row["total_builds"] < 5:
        return "⚠️ Review - low build count test job"
    else:
        return "📋 Review - active test job"


def get_inactive_job_recommendation(row):
    """Generate recommendation for inactive jobs"""
    if pd.notna(row["days_since_last_build"]) and row["days_since_last_build"] > 180:
        return "🗑️ Strong candidate for removal - very old"
    elif pd.notna(row["days_since_last_build"]) and row["days_since_last_build"] > 90:
        return "📋 Review for archiving - moderately old"
    else:
        return "👀 Monitor - recently inactive"


def get_disabled_job_recommendation(row):
    """Generate recommendation for disabled jobs"""
    if pd.notna(row["days_since_last_build"]) and row["days_since_last_build"] > DashboardConfig.INACTIVE_JOB_THRESHOLD_DAYS:
        return "🗑️ Consider removal - disabled and inactive"
    else:
        return "📋 Review - disabled but recently active"


def render_analytics_tab(df):
    """Render the Analytics tab with modern styling and enhanced visualizations"""
    # Filter out jobs without duration data
    jobs_with_duration = df[df["avg_build_duration"] > 0].copy()
    
    if jobs_with_duration.empty:
        st.warning("No build duration data available. Please refresh the data to see analytics.")
        return
    
    # Convert duration from milliseconds to minutes for better readability
    jobs_with_duration["avg_build_duration_min"] = jobs_with_duration["avg_build_duration"] / 60000
    jobs_with_duration["last_build_duration_min"] = jobs_with_duration["last_build_duration"] / 60000
    jobs_with_duration["avg_successful_duration_min"] = jobs_with_duration["avg_successful_duration"] / 60000
    jobs_with_duration["avg_failed_duration_min"] = jobs_with_duration["avg_failed_duration"] / 60000
    
    # Create sub-tabs with modern styling
    analytics_tab1, analytics_tab2, analytics_tab3 = st.tabs([
        "⏱️ Build Duration Analysis", 
        "📊 Performance Insights",
        "🔍 Outlier Analysis"
    ])
    
    with analytics_tab1:
        render_build_duration_analysis(jobs_with_duration)
    
    with analytics_tab2:
        render_performance_insights(jobs_with_duration)
    
    with analytics_tab3:
        render_outlier_analysis(jobs_with_duration, jobs_with_duration)


def render_build_duration_analysis(df):
    """Render build duration analysis with modern styling and enhanced charts"""
    
    # Data cleaning: Remove unrealistic values (more than 24 hours = 1440 minutes)
    df_clean = df[df["avg_build_duration_min"] <= 1440].copy()
    
    if len(df_clean) < len(df):
        df = df_clean
    
    # Duration statistics with modern styling
    st.markdown("""
    <div class="section-header">
        <h2>📊 Duration Statistics</h2>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_duration = df["avg_build_duration_min"].mean()
        st.metric("Average Build Duration", f"{avg_duration:.1f} min")
    
    with col2:
        median_duration = df["avg_build_duration_min"].median()
        st.metric("Median Build Duration", f"{median_duration:.1f} min")
    
    with col3:
        max_duration = df["avg_build_duration_min"].max()
        if max_duration > 60:
            # Format as hours if more than 60 minutes
            max_duration_hrs = max_duration / 60
            st.metric("Longest Average Build", f"{max_duration_hrs:.1f} hours")
        else:
            st.metric("Longest Average Build", f"{max_duration:.1f} min")
    
    with col4:
        total_build_time = df["total_build_duration"].sum() / 60000 / 60  # Convert to hours
        st.metric("Total Build Time", f"{total_build_time:.1f} hours")
    
    # Duration distribution chart with modern styling
    st.markdown("""
    <div class="section-header">
        <h2>📊 Build Duration Distribution</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Create duration bins
    df["duration_bin"] = pd.cut(df["avg_build_duration_min"], 
                               bins=[0, 5, 15, 30, 60, 120, float('inf')],
                               labels=["0-5 min", "5-15 min", "15-30 min", "30-60 min", "1-2 hours", "2+ hours"])
    
    duration_dist = df["duration_bin"].value_counts().sort_index()
    
    fig = go.Figure(data=[go.Bar(
        x=duration_dist.index,
        y=duration_dist.values,
        marker_color='#6366f1',
        marker_line_color='#4f46e5',
        marker_line_width=1,
        opacity=0.8
    )])
    
    fig.update_layout(
        title="Distribution of Average Build Durations",
        xaxis_title="Duration Range",
        yaxis_title="Number of Jobs",
        height=400,
        margin=dict(t=50, b=50, l=50, r=50),
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Duration vs Success Rate scatter plot with modern styling
    st.markdown("""
    <div class="section-header">
        <h2>📈 Duration vs Success Rate Correlation</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Create color mapping for status
    color_map = {
        'SUCCESS': '#10b981',
        'FAILURE': '#ef4444',
        'UNSTABLE': '#f59e0b',
        'ABORTED': '#8b5cf6',
        'IN_PROGRESS': '#06b6d4'
    }
    
    fig = go.Figure()
    
    for status in df['last_build_status'].unique():
        status_data = df[df['last_build_status'] == status]
        fig.add_trace(go.Scatter(
            x=status_data["avg_build_duration_min"],
            y=status_data["success_rate"],
            mode='markers',
            name=status,
            marker=dict(
                color=color_map.get(status, '#6366f1'),
                size=8,
                opacity=0.7
            ),
            hovertemplate='<b>%{text}</b><br>' +
                         'Duration: %{x:.1f} min<br>' +
                         'Success Rate: %{y:.1f}%<br>' +
                         'Status: ' + status +
                         '<extra></extra>',
            text=status_data['name']
        ))
    
    fig.update_layout(
        title="Build Duration vs Success Rate",
        xaxis_title="Average Build Duration (minutes)",
        yaxis_title="Success Rate (%)",
        height=500,
        margin=dict(t=50, b=50, l=50, r=50),
        hovermode='closest'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Longest builds table with modern styling
    st.markdown("""
    <div class="section-header">
        <h2>🐌 Longest Running Jobs</h2>
    </div>
    """, unsafe_allow_html=True)
    
    longest_jobs = df.nlargest(10, "avg_build_duration_min")[["name", "folder", "avg_build_duration_min", "success_rate", "total_builds"]]
    
    st.dataframe(
        longest_jobs,
        column_config={
            "avg_build_duration_min": st.column_config.NumberColumn("Avg Duration (min)", format="%.1f"),
            "success_rate": st.column_config.NumberColumn("Success Rate (%)", format="%.1f"),
            "total_builds": st.column_config.NumberColumn("Total Builds", format="%d"),
        },
        use_container_width=True
    )


def render_outlier_analysis(df_clean, df_original):
    """Render outlier analysis with explanations and recommendations"""
    st.markdown("""
    <div class="section-header">
        <h2>🔍 Outlier Analysis</h2>
        <p>Jobs with unusual characteristics that may need attention</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Find outliers (jobs with unrealistic build durations)
    outliers = df_clean[df_clean["avg_build_duration_min"] > 1440].copy()
    
    if not outliers.empty:
        st.warning(f"⚠️ Found {len(outliers)} jobs with unrealistic build durations (>24 hours)")
        
        # Add analysis and recommendations
        outliers["outlier_type"] = outliers.apply(analyze_outlier_reason, axis=1)
        outliers["recommendation"] = outliers.apply(get_outlier_recommendation, axis=1)
        
        # Display outliers table
        st.markdown("""
        <div class="section-header">
            <h2>🐌 Unusually Long Build Jobs</h2>
        </div>
        """, unsafe_allow_html=True)
        
        st.dataframe(
            outliers[["name", "folder", "avg_build_duration_min", "last_build_status", "total_builds", "outlier_type", "recommendation", "url"]],
            column_config={
                "url": st.column_config.LinkColumn("🔗 Job URL"),
                "avg_build_duration_min": st.column_config.NumberColumn("Avg Duration (min)", format="%.1f"),
                "total_builds": st.column_config.NumberColumn("Total Builds", format="%d"),
            },
            use_container_width=True
        )
        
        # Summary insights
        st.markdown("""
        <div class="section-header">
            <h2>💡 Outlier Insights</h2>
        </div>
        """, unsafe_allow_html=True)
        
        outlier_types = outliers["outlier_type"].value_counts()
        for outlier_type, count in outlier_types.items():
            st.info(f"**{outlier_type}**: {count} jobs")
            
    else:
        st.success("🎉 No outliers found! All jobs have realistic build durations.")


def analyze_outlier_reason(row):
    """Analyze why a job might be an outlier"""
    duration_hrs = row["avg_build_duration_min"] / 60
    
    if duration_hrs > 168:  # More than 1 week
        return "🚨 Extremely Long Build (>1 week)"
    elif duration_hrs > 72:  # More than 3 days
        return "⚠️ Very Long Build (3+ days)"
    elif duration_hrs > 48:  # More than 2 days
        return "🐌 Long Build (2+ days)"
    elif duration_hrs > 24:  # More than 1 day
        return "⏰ Extended Build (1+ day)"
    else:
        return "📊 Unusual Build Duration"


def get_outlier_recommendation(row):
    """Get recommendation for outlier job"""
    duration_hrs = row["avg_build_duration_min"] / 60
    
    if duration_hrs > 168:
        return "🔧 Investigate immediately - likely stuck or misconfigured"
    elif duration_hrs > 72:
        return "📋 Review build process - consider optimization or parallelization"
    elif duration_hrs > 48:
        return "👀 Monitor closely - may need process improvements"
    elif duration_hrs > 24:
        return "📊 Analyze build steps - look for optimization opportunities"
    else:
        return "🔍 Review build configuration"


def render_performance_insights(df):
    """Render performance insights with modern styling and enhanced visualizations"""
    # Data cleaning: Remove unrealistic values (more than 24 hours = 1440 minutes)
    df_clean = df[df["avg_build_duration_min"] <= 1440].copy()
    if len(df_clean) < len(df):
        df = df_clean
    
    # Calculate insights
    total_jobs = len(df)
    avg_duration = df["avg_build_duration_min"].mean()
    median_duration = df["avg_build_duration_min"].median()
    max_duration = df["avg_build_duration_min"].max()
    
    # KPI Cards with modern styling
    st.markdown("""
    <div class="section-header">
        <h2>📈 Key Metrics</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Custom CSS for equal-sized KPI cards
    st.markdown("""
    <style>
    .stMetric {
        text-align: center !important;
        height: 120px !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        align-items: center !important;
    }
    .stMetric > div {
        text-align: center !important;
    }
    .stMetric label {
        text-align: center !important;
        justify-content: center !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Average Build Duration", f"{avg_duration:.1f} min")
    
    with col2:
        st.metric("Median Build Duration", f"{median_duration:.1f} min")
    
    with col3:
        st.metric("Longest Average Build", f"{max_duration:.1f} min")
    
    with col4:
        total_build_time = df["total_build_duration"].sum() / 60000 / 60  # Convert to hours
        st.metric("Total Build Time", f"{total_build_time:.1f} hours")
    
    # Performance insights with modern styling
    st.markdown("""
    <div class="section-header">
        <h2>🎯 Performance Insights</h2>
    </div>
    """, unsafe_allow_html=True)
    
    insights = []
    
    if avg_duration > 30:
        insights.append("⚠️ **Average build duration is high** - Consider optimizing build processes or parallelization")
    elif avg_duration < 10:
        insights.append("💡 **Average build duration is low** - This might indicate efficient builds")
    
    if median_duration > 30:
        insights.append("⚠️ **Median build duration is high** - This could indicate a slow-moving pipeline or a bottleneck")
    elif median_duration < 10:
        insights.append("💡 **Median build duration is low** - This might be a sign of efficient builds")
    
    if max_duration > 60:
        insights.append("⚠️ **Longest average build is high** - This could indicate a slow-moving pipeline or a bottleneck")
    elif max_duration < 10:
        insights.append("💡 **Longest average build is low** - This might be a sign of efficient builds")
    
    if total_build_time > 100:
        insights.append("⚠️ **Total build time is high** - Consider optimizing build processes or parallelization")
    elif total_build_time < 50:
        insights.append("💡 **Total build time is low** - This might indicate efficient builds")
    
    if not insights:
        insights.append("🎉 **Great performance!** - Your Jenkins instance is well-optimized")
    
    for insight in insights:
        st.markdown(f"• {insight}")
    
    # Folder analysis with modern styling
    st.markdown("""
    <div class="section-header">
        <h2>📁 Performance by Folder</h2>
    </div>
    """, unsafe_allow_html=True)
    
    folder_performance = df.groupby("folder").agg({
        "avg_build_duration_min": "mean",
        "success_rate": "mean",
        "name": "count"
    }).rename(columns={"name": "job_count"})
    
    # Only show folders with multiple jobs
    folder_performance = folder_performance[folder_performance["job_count"] >= 3].sort_values("avg_build_duration_min", ascending=False)
    
    if not folder_performance.empty:
        fig = go.Figure(data=[go.Bar(
            x=folder_performance.index,
            y=folder_performance["avg_build_duration_min"],
            marker_color='#8b5cf6',
            marker_line_color='#7c3aed',
            marker_line_width=1,
            opacity=0.8
        )])
        
        fig.update_layout(
            title="Average Build Duration by Folder",
            xaxis_title="Folder",
            yaxis_title="Duration (minutes)",
            height=400,
            margin=dict(t=50, b=50, l=50, r=50),
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Show folder details with modern styling
        st.markdown("""
        <div class="section-header">
            <h2>📊 Folder Details</h2>
        </div>
        """, unsafe_allow_html=True)
        
        st.dataframe(
            folder_performance,
            column_config={
                "avg_build_duration_min": st.column_config.NumberColumn("Avg Duration (min)", format="%.1f"),
                "success_rate": st.column_config.NumberColumn("Success Rate (%)", format="%.1f"),
                "job_count": st.column_config.NumberColumn("Job Count", format="%d"),
            },
            use_container_width=True
        )


def render_qa_dashboard_tab(df):
    """Render the QA Dashboard tab showing only pipelines explicitly tagged for Selenium run via description."""
    
    # Strict filter: only pipelines whose description contains all required metadata markers
    import re
    def has_required_metadata(desc: str) -> bool:
        if not isinstance(desc, str):
            return False
        try:
            norm = re.sub(r"<[^>]+>", " ", str(desc))
            norm = re.sub(r"\s+", " ", norm).strip().lower()
        except Exception:
            norm = str(desc).lower()
        # Include pipeline if ANY one of these markers exists
        patterns_any = [
            r"\bowner_name\s*:\s*qe\b",
            r"\bowner_email\s*:\s*qe@digite\.com\b",
            r"\bdescription\s*:\s*this pipeline used for qe common app deployment\b",
            r"\bother_tag\s*:\s*selenium\b",
            r"\btags\s*:\s*selenium-run\b",
        ]
        return any(re.search(p, norm, flags=re.IGNORECASE) for p in patterns_any)

    qa_pipelines = df[df["description"].apply(has_required_metadata)].copy()
    
    if qa_pipelines.empty:
        st.warning("No pipelines found with required QA metadata in Description.")
        st.info("💡 **Tip**: Ensure the job Description contains all required markers: Tags:Selenium-run, Owner_Name: qe, Owner_Email: qe@digite.com, Description: This Pipeline used for qe common app deployment, Other_Tag: Selenium. Then sync data.")
        return
    
    # Compute display name: keep Nimble E2E Selenium as-is; otherwise use module folder from URL
    def compute_display_name(row):
        try:
            name = row.get("name", "")
            if name == "Nimble E2E Selenium":
                return name
            import re
            from urllib.parse import unquote
            url = unquote(str(row.get("url", "")))
            # Regex: capture module after /job/product_modules/job/<module>/
            m = re.search(r"/job/product_modules/job/([^/]+)/", url, flags=re.IGNORECASE)
            if m:
                return m.group(1)
            # Fallback: derive from folder path if available
            folder = str(row.get("folder", ""))
            if folder.startswith("product_modules/"):
                parts = folder.split("/")
                if len(parts) >= 2:
                    return parts[1]
            return name
        except Exception:
            return row.get("name", "")

    qa_pipelines["display_name"] = qa_pipelines.apply(compute_display_name, axis=1)

    # Convert duration from milliseconds to minutes for better readability
    qa_pipelines["avg_build_duration_min"] = qa_pipelines["avg_build_duration"] / 60000
    qa_pipelines["last_build_duration_min"] = qa_pipelines["last_build_duration"] / 60000
    qa_pipelines["avg_successful_duration_min"] = qa_pipelines["avg_successful_duration"] / 60000
    qa_pipelines["avg_failed_duration_min"] = qa_pipelines["avg_failed_duration"] / 60000
    
    # Header section
    st.markdown(f"""
    <div class="modern-header">
        <h1>🧪 QA Dashboard - Selected Pipelines</h1>
        <p style=\"color: #ffffff;\">Pipelines from the configured Jenkins paths</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create sub-tabs for different QA analyses
    qa_tab1, qa_tab2, qa_tab3, qa_tab4, qa_tab5, qa_tab6 = st.tabs([
        "📊 Pipeline Overview", 
        "📈 Performance Analysis", 
        "🔍 Build Analysis",
        "📋 Build Test Results",
        "📊 Detailed Reports",
        "🚀 SwiftEnterprise"
    ])
    
    with qa_tab1:
        render_qa_pipeline_overview(qa_pipelines)
    
    with qa_tab2:
        render_qa_performance_analysis(qa_pipelines)
    
    with qa_tab3:
        render_qa_build_analysis(qa_pipelines)
    
    with qa_tab4:
        render_qa_build_test_results(qa_pipelines)
    
    with qa_tab5:
        render_qa_detailed_reports(qa_pipelines)
    
    with qa_tab6:
        render_swift_enterprise_table(df)


def render_qa_pipeline_overview(qa_pipelines):
    """Render QA pipeline overview with key metrics"""
    
    st.markdown("""
    <div class="section-header">
        <h2>🎯 QA Pipeline Key Metrics</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Calculate key metrics
    total_pipelines = len(qa_pipelines)
    avg_success_rate = qa_pipelines["success_rate"].mean()
    avg_duration = qa_pipelines["avg_build_duration_min"].mean()
    total_builds = qa_pipelines["total_builds"].sum()
    
    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "🧪 QA Pipelines", 
            total_pipelines,
            "E2E Test Suites"
        )
    
    with col2:
        color = "normal" if avg_success_rate > 80 else "inverse"
        st.metric(
            "✅ Avg Success Rate", 
            f"{avg_success_rate:.1f}%",
            delta_color=color
        )
    
    with col3:
        st.metric(
            "⏱️ Avg Duration", 
            f"{avg_duration:.1f} min",
            f"({avg_duration/60:.1f} hours)"
        )
    
    with col4:
        st.metric(
            "🔢 Total Builds", 
            total_builds,
            "All pipelines"
        )
    
    # Pipeline Status Distribution
    st.markdown("""
    <div class="section-header">
        <h2>📊 Pipeline Status Distribution</h2>
    </div>
    """, unsafe_allow_html=True)
    
    status_counts = qa_pipelines["last_build_status"].value_counts()
    
    # Create pie chart for status distribution
    fig = go.Figure(data=[go.Pie(
        labels=status_counts.index,
        values=status_counts.values,
        hole=0.4,
        marker_colors=['#ef4444', '#059669', '#d97706', '#3b82f6', '#8b5cf6'],
        textinfo='label+percent+value',
        textfont_size=14,
        hoverinfo='label+value+percent'
    )])
    
    fig.update_layout(
        title="QA Pipeline Status Distribution",
        showlegend=True,
        height=400,
        margin=dict(t=50, b=50, l=50, r=50)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Pipeline Summary Table
    st.markdown("""
    <div class="section-header">
        <h2>📋 Pipeline Summary</h2>
    </div>
    """, unsafe_allow_html=True)
    
    summary_df = qa_pipelines[["display_name", "folder", "last_build_status", "success_rate", "avg_build_duration_min", "total_builds", "url"]].copy()
    
    st.dataframe(
        summary_df,
        column_config={
            "url": st.column_config.LinkColumn("🔗 Pipeline URL"),
            "last_build_status": st.column_config.SelectboxColumn(
                "🎯 Status",
                options=sorted(qa_pipelines["last_build_status"].unique())
            ),
            "success_rate": st.column_config.NumberColumn(
                "📊 Success Rate (%)",
                format="%.1f%%",
                help="Percentage of successful builds"
            ),
            "avg_build_duration_min": st.column_config.NumberColumn(
                "⏱️ Avg Duration (min)",
                format="%.1f",
                help="Average build duration in minutes"
            ),
            "total_builds": st.column_config.NumberColumn(
                "🔢 Total Builds",
                format="%d"
            ),
            "display_name": st.column_config.TextColumn("Pipeline"),
        },
        use_container_width=True,
        hide_index=True
    )


def render_qa_performance_analysis(qa_pipelines):
    """Render QA performance analysis with duration statistics and correlations"""
    
    st.markdown("""
    <div class="section-header">
        <h2>📊 Duration Statistics</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Duration statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_duration = qa_pipelines["avg_build_duration_min"].mean()
        st.metric("Average Duration", f"{avg_duration:.1f} min")
    
    with col2:
        median_duration = qa_pipelines["avg_build_duration_min"].median()
        st.metric("Median Duration", f"{median_duration:.1f} min")
    
    with col3:
        max_duration = qa_pipelines["avg_build_duration_min"].max()
        st.metric("Longest Duration", f"{max_duration:.1f} min")
    
    with col4:
        min_duration = qa_pipelines["avg_build_duration_min"].min()
        st.metric("Shortest Duration", f"{min_duration:.1f} min")
    
    # Build Duration Distribution
    st.markdown("""
    <div class="section-header">
        <h2>📊 Build Duration Distribution</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Create histogram of build durations
    fig = go.Figure(data=[go.Histogram(
        x=qa_pipelines["avg_build_duration_min"],
        nbinsx=10,
        marker_color='#6366f1',
        marker_line_color='#4f46e5',
        marker_line_width=1,
        opacity=0.8
    )])
    
    fig.update_layout(
        title="Distribution of QA Pipeline Build Durations",
        xaxis_title="Duration (minutes)",
        yaxis_title="Number of Pipelines",
        height=400,
        margin=dict(t=50, b=50, l=50, r=50),
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Duration vs Success Rate Correlation
    st.markdown("""
    <div class="section-header">
        <h2>📈 Duration vs Success Rate Correlation</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Create scatter plot
    fig = go.Figure()
    
    # Color mapping for status
    color_map = {
        'SUCCESS': '#10b981',
        'FAILURE': '#ef4444',
        'UNSTABLE': '#f59e0b',
        'ABORTED': '#8b5cf6',
        'IN_PROGRESS': '#06b6d4',
        'Not Built': '#6b7280'
    }
    
    for status in qa_pipelines['last_build_status'].unique():
        status_data = qa_pipelines[qa_pipelines['last_build_status'] == status]
        fig.add_trace(go.Scatter(
            x=status_data["avg_build_duration_min"],
            y=status_data["success_rate"],
            mode='markers+text',
            name=status,
            text=status_data['display_name'],
            textposition="top center",
            marker=dict(
                color=color_map.get(status, '#6366f1'),
                size=12,
                opacity=0.8
            ),
            hovertemplate='<b>%{text}</b><br>' +
                         'Duration: %{x:.1f} min<br>' +
                         'Success Rate: %{y:.1f}%<br>' +
                         'Status: ' + status +
                         '<extra></extra>'
        ))
    
    fig.update_layout(
        title="QA Pipeline Duration vs Success Rate Analysis",
        xaxis_title="Average Build Duration (minutes)",
        yaxis_title="Success Rate (%)",
        height=500,
        margin=dict(t=50, b=50, l=50, r=50),
        hovermode='closest'
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_qa_build_analysis(qa_pipelines):
    """Render detailed build analysis with pass/fail trends"""
    
    st.markdown("""
    <div class="section-header">
        <h2>🔍 Build Success/Failure Analysis</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Build success analysis
    col1, col2 = st.columns(2)
    
    with col1:
        # Success vs Failure counts
        success_data = []
        failure_data = []
        pipeline_names = []
        
        for _, pipeline in qa_pipelines.iterrows():
            pipeline_names.append(pipeline['display_name'])
            success_data.append(pipeline['success_count'])
            failure_data.append(pipeline['failure_count'])
        
        fig = go.Figure(data=[
            go.Bar(name='Success', x=pipeline_names, y=success_data, marker_color='#10b981'),
            go.Bar(name='Failure', x=pipeline_names, y=failure_data, marker_color='#ef4444')
        ])
        
        fig.update_layout(
            title="Success vs Failure Builds",
            xaxis_title="Pipeline",
            yaxis_title="Number of Builds",
            barmode='stack',
            height=400,
            margin=dict(t=50, b=50, l=50, r=50)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Success rate comparison
        fig = go.Figure(data=[go.Bar(
            x=qa_pipelines['display_name'],
            y=qa_pipelines['success_rate'],
            marker_color=['#10b981' if rate >= 50 else '#ef4444' for rate in qa_pipelines['success_rate']],
            text=[f"{rate:.1f}%" for rate in qa_pipelines['success_rate']],
            textposition='auto',
        )])
        
        fig.update_layout(
            title="Success Rate Comparison",
            xaxis_title="Pipeline",
            yaxis_title="Success Rate (%)",
            height=400,
            margin=dict(t=50, b=50, l=50, r=50),
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Build trend analysis (if we have build history data)
    st.markdown("""
    <div class="section-header">
        <h2>📈 Build Performance Trends</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Performance insights
    insights = []
    
    for _, pipeline in qa_pipelines.iterrows():
        name = pipeline['display_name']
        success_rate = pipeline['success_rate']
        duration = pipeline['avg_build_duration_min']
        
        if success_rate < 20:
            insights.append(f"🚨 **{name}**: Critical - Very low success rate ({success_rate:.1f}%)")
        elif success_rate < 50:
            insights.append(f"⚠️ **{name}**: Warning - Low success rate ({success_rate:.1f}%)")
        elif success_rate < 80:
            insights.append(f"📊 **{name}**: Fair - Moderate success rate ({success_rate:.1f}%)")
        else:
            insights.append(f"✅ **{name}**: Good - High success rate ({success_rate:.1f}%)")
        
        if duration > 300:  # > 5 hours
            insights.append(f"🐌 **{name}**: Very long build duration ({duration:.1f} min)")
        elif duration > 180:  # > 3 hours
            insights.append(f"⏰ **{name}**: Long build duration ({duration:.1f} min)")
    
    if insights:
        st.markdown("### 💡 Performance Insights:")
        for insight in insights:
            st.markdown(f"• {insight}")
    else:
        st.success("🎉 All QA pipelines are performing well!")


def render_qa_build_test_results(qa_pipelines):
    """Render detailed build-wise test results with pass/fail data"""
    
    st.markdown("""
    <div class="section-header">
        <h2>📋 Build-wise Test Results</h2>
        <p>Detailed pass/fail analysis for each build with clickable navigation</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create a comprehensive table with all build test results
    all_build_results = []
    
    for _, pipeline in qa_pipelines.iterrows():
        pipeline_name = pipeline['display_name']
        build_test_results = pipeline.get('build_test_results', [])
        
        if not build_test_results:
            continue
            
        for result in build_test_results:
            all_build_results.append({
                'pipeline': pipeline_name,
                'build_number': result['build_number'],
                'build_url': result['build_url'],
                'build_result': result['build_result'],
                'total_scenarios': result['total_scenarios'],
                'passed_scenarios': result['passed_scenarios'],
                'failed_scenarios': result['failed_scenarios'],
                'scenario_pass_rate': result['scenario_pass_rate'],
                'total_features': result['total_features'],
                'passed_features': result['passed_features'],
                'failed_features': result['failed_features'],
                'feature_pass_rate': result['feature_pass_rate'],
                'total_steps': result['total_steps'],
                'passed_steps': result['passed_steps'],
                'failed_steps': result['failed_steps'],
                'step_pass_rate': result['step_pass_rate'],
                'duration_min': result['duration'] / 60000 if result['duration'] else 0,
                'timestamp': result['timestamp']
            })
    
    if not all_build_results:
        st.warning("No test results data available for the selected pipelines.")
        st.info("💡 **Tip**: Only pipelines with Description 'Tags:Selenium-run' are processed for test results.")
        return
    
    # Convert to DataFrame for easier manipulation
    import pandas as pd
    results_df = pd.DataFrame(all_build_results)
    
    # Build Results Summary
    st.markdown("""
    <div class="section-header">
        <h2>📊 Test Results Summary</h2>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_builds = len(results_df)
        st.metric("Total Builds", total_builds)
    
    with col2:
        avg_scenario_pass_rate = results_df['scenario_pass_rate'].mean()
        st.metric("Avg Scenario Pass Rate", f"{avg_scenario_pass_rate:.1f}%")
    
    with col3:
        avg_feature_pass_rate = results_df['feature_pass_rate'].mean()
        st.metric("Avg Feature Pass Rate", f"{avg_feature_pass_rate:.1f}%")
    
    with col4:
        total_scenarios = results_df['total_scenarios'].sum()
        total_passed = results_df['passed_scenarios'].sum()
        overall_pass_rate = (total_passed / total_scenarios * 100) if total_scenarios > 0 else 0
        st.metric("Overall Pass Rate", f"{overall_pass_rate:.1f}%")
    
    # Build Results Table with Navigation
    st.markdown("""
    <div class="section-header">
        <h2>🔗 Build Results Table (Click to Navigate)</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Display interactive table (pipeline column already uses display_name)
    st.dataframe(
        results_df[['pipeline', 'build_number', 'build_result', 'total_scenarios', 'passed_scenarios', 
                   'failed_scenarios', 'scenario_pass_rate', 'total_features', 'passed_features', 
                   'failed_features', 'feature_pass_rate', 'duration_min', 'build_url']],
        column_config={
            "build_url": st.column_config.LinkColumn(
                "🔗 Build Link",
                help="Click to open build in Jenkins",
                display_text="Open Build"
            ),
            "pipeline": st.column_config.TextColumn("Pipeline (module)"),
            "build_number": st.column_config.NumberColumn("Build #", format="%d"),
            "build_result": st.column_config.SelectboxColumn("Status"),
            "total_scenarios": st.column_config.NumberColumn("Total Scenarios", format="%d"),
            "passed_scenarios": st.column_config.NumberColumn("✅ Passed", format="%d"),
            "failed_scenarios": st.column_config.NumberColumn("❌ Failed", format="%d"),
            "scenario_pass_rate": st.column_config.NumberColumn("Scenario Pass %", format="%.1f%%"),
            "total_features": st.column_config.NumberColumn("Total Features", format="%d"),
            "passed_features": st.column_config.NumberColumn("✅ Features", format="%d"),
            "failed_features": st.column_config.NumberColumn("❌ Features", format="%d"),
            "feature_pass_rate": st.column_config.NumberColumn("Feature Pass %", format="%.1f%%"),
            "duration_min": st.column_config.NumberColumn("Duration (min)", format="%.1f"),
        },
        use_container_width=True,
        hide_index=True
    )
    
    # Build Trend Analysis
    st.markdown("""
    <div class="section-header">
        <h2>📈 Build Trend Analysis</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Sort by build number for trend analysis
    results_df_sorted = results_df.sort_values(['pipeline', 'build_number'])
    
    # Create trend charts for each pipeline
    for pipeline_name in results_df['pipeline'].unique():
        pipeline_data = results_df_sorted[results_df_sorted['pipeline'] == pipeline_name]
        
        st.markdown(f"### 🧪 {pipeline_name}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Scenario pass rate trend
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=pipeline_data['build_number'],
                y=pipeline_data['scenario_pass_rate'],
                mode='lines+markers',
                name='Scenario Pass Rate',
                line=dict(color='#10b981', width=3),
                marker=dict(size=8)
            ))
            
            fig.update_layout(
                title=f"Scenario Pass Rate Trend - {pipeline_name}",
                xaxis_title="Build Number",
                yaxis_title="Pass Rate (%)",
                height=300,
                margin=dict(t=50, b=50, l=50, r=50)
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Pass/Fail count by build
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=pipeline_data['build_number'],
                y=pipeline_data['passed_scenarios'],
                name='Passed Scenarios',
                marker_color='#10b981'
            ))
            fig.add_trace(go.Bar(
                x=pipeline_data['build_number'],
                y=pipeline_data['failed_scenarios'],
                name='Failed Scenarios',
                marker_color='#ef4444'
            ))
            
            fig.update_layout(
                title=f"Pass/Fail Count by Build - {pipeline_name}",
                xaxis_title="Build Number",
                yaxis_title="Number of Scenarios",
                barmode='stack',
                height=300,
                margin=dict(t=50, b=50, l=50, r=50)
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    # Test Failure Analysis
    st.markdown("""
    <div class="section-header">
        <h2>🔍 Test Failure Analysis</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Get builds with failures
    failed_builds = results_df[results_df['failed_scenarios'] > 0]
    
    if not failed_builds.empty:
        st.markdown("### 🚨 Builds with Test Failures")
        
        failure_summary = failed_builds.groupby('pipeline').agg({
            'build_number': 'count',
            'failed_scenarios': 'sum',
            'scenario_pass_rate': 'mean'
        }).round(1)
        
        failure_summary.columns = ['Builds with Failures', 'Total Failed Scenarios', 'Avg Pass Rate']
        
        st.dataframe(
            failure_summary,
            column_config={
                "Builds with Failures": st.column_config.NumberColumn(format="%d"),
                "Total Failed Scenarios": st.column_config.NumberColumn(format="%d"),
                "Avg Pass Rate": st.column_config.NumberColumn(format="%.1f%%"),
            },
            use_container_width=True
        )
        
        # Most problematic builds
        st.markdown("### 🎯 Most Problematic Builds")
        worst_builds = results_df.nsmallest(10, 'scenario_pass_rate')[
            ['pipeline', 'build_number', 'build_result', 'scenario_pass_rate', 'failed_scenarios', 'build_url']
        ]
        
        st.dataframe(
            worst_builds,
            column_config={
                "build_url": st.column_config.LinkColumn("🔗 Investigate"),
                "scenario_pass_rate": st.column_config.NumberColumn("Pass Rate", format="%.1f%%"),
                "failed_scenarios": st.column_config.NumberColumn("Failed Scenarios", format="%d"),
            },
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("🎉 No test failures found in recent builds!")
    
    # Build Performance Insights
    st.markdown("""
    <div class="section-header">
        <h2>💡 Performance Insights</h2>
    </div>
    """, unsafe_allow_html=True)
    
    insights = []
    
    for pipeline_name in results_df['pipeline'].unique():
        pipeline_data = results_df[results_df['pipeline'] == pipeline_name]
        avg_pass_rate = pipeline_data['scenario_pass_rate'].mean()
        recent_builds = pipeline_data.nlargest(5, 'build_number')
        recent_avg = recent_builds['scenario_pass_rate'].mean()
        
        if avg_pass_rate < 50:
            insights.append(f"🚨 **{pipeline_name}**: Critical - Very low overall pass rate ({avg_pass_rate:.1f}%)")
        elif avg_pass_rate < 80:
            insights.append(f"⚠️ **{pipeline_name}**: Warning - Below target pass rate ({avg_pass_rate:.1f}%)")
        else:
            insights.append(f"✅ **{pipeline_name}**: Good - Healthy pass rate ({avg_pass_rate:.1f}%)")
        
        if recent_avg < avg_pass_rate - 10:
            insights.append(f"📉 **{pipeline_name}**: Recent builds show declining trend (Recent: {recent_avg:.1f}% vs Overall: {avg_pass_rate:.1f}%)")
        elif recent_avg > avg_pass_rate + 10:
            insights.append(f"📈 **{pipeline_name}**: Recent builds show improvement (Recent: {recent_avg:.1f}% vs Overall: {avg_pass_rate:.1f}%)")
    
    if insights:
        for insight in insights:
            st.markdown(f"• {insight}")
    else:
        st.success("🎉 All pipelines are performing well!")


def render_qa_detailed_reports(qa_pipelines):
    """Render detailed QA reports and recommendations"""
    
    st.markdown("""
    <div class="section-header">
        <h2>📋 Detailed QA Pipeline Report</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Detailed pipeline information table
    detailed_df = qa_pipelines[[
        "name", "folder", "last_build_status", "success_rate", 
        "avg_build_duration_min", "total_builds", "success_count", 
        "failure_count", "days_since_last_build", "url"
    ]].copy()
    
    st.dataframe(
        detailed_df,
        column_config={
            "url": st.column_config.LinkColumn("🔗 Pipeline URL"),
            "last_build_status": st.column_config.SelectboxColumn("🎯 Status"),
            "success_rate": st.column_config.NumberColumn("📊 Success Rate (%)", format="%.1f%%"),
            "avg_build_duration_min": st.column_config.NumberColumn("⏱️ Avg Duration (min)", format="%.1f"),
            "total_builds": st.column_config.NumberColumn("🔢 Total Builds", format="%d"),
            "success_count": st.column_config.NumberColumn("✅ Success Count", format="%d"),
            "failure_count": st.column_config.NumberColumn("❌ Failure Count", format="%d"),
            "days_since_last_build": st.column_config.NumberColumn("📅 Days Since Last Build", format="%d"),
        },
        use_container_width=True,
        hide_index=True
    )
    
    # QA Health Score
    st.markdown("""
    <div class="section-header">
        <h2>🎯 QA Health Score</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Calculate health scores for each pipeline
    health_scores = []
    
    for _, pipeline in qa_pipelines.iterrows():
        score = 0
        factors = []
        
        # Success rate factor (40 points max)
        success_rate = pipeline['success_rate']
        if success_rate >= 90:
            score += 40
            factors.append("✅ Excellent success rate")
        elif success_rate >= 70:
            score += 30
            factors.append("📊 Good success rate")
        elif success_rate >= 50:
            score += 20
            factors.append("⚠️ Fair success rate")
        else:
            score += 10
            factors.append("🚨 Poor success rate")
        
        # Duration factor (30 points max)
        duration = pipeline['avg_build_duration_min']
        if duration <= 60:  # <= 1 hour
            score += 30
            factors.append("⚡ Fast execution")
        elif duration <= 180:  # <= 3 hours
            score += 20
            factors.append("📊 Moderate duration")
        elif duration <= 300:  # <= 5 hours
            score += 10
            factors.append("⏰ Slow execution")
        else:
            score += 5
            factors.append("🐌 Very slow execution")
        
        # Activity factor (20 points max)
        days_since = pipeline.get('days_since_last_build', 0)
        if pd.isna(days_since) or days_since <= 1:
            score += 20
            factors.append("🔄 Recently active")
        elif days_since <= 7:
            score += 15
            factors.append("📅 Active this week")
        elif days_since <= 30:
            score += 10
            factors.append("📊 Active this month")
        else:
            score += 5
            factors.append("⏰ Inactive")
        
        # Build count factor (10 points max)
        total_builds = pipeline['total_builds']
        if total_builds >= 50:
            score += 10
            factors.append("📈 Well-tested")
        elif total_builds >= 20:
            score += 7
            factors.append("📊 Adequately tested")
        elif total_builds >= 5:
            score += 4
            factors.append("📋 Limited testing")
        else:
            score += 1
            factors.append("🚨 Minimal testing")
        
        health_scores.append({
            'name': pipeline['display_name'],
            'score': score,
            'grade': 'A' if score >= 85 else 'B' if score >= 70 else 'C' if score >= 50 else 'D',
            'factors': factors
        })
    
    # Display health scores
    for health in health_scores:
        score_color = "#10b981" if health['score'] >= 85 else "#f59e0b" if health['score'] >= 70 else "#ef4444"
        
        st.markdown(f"""
        <div style="border: 2px solid {score_color}; border-radius: 10px; padding: 15px; margin: 10px 0; background-color: rgba(255,255,255,0.05);">
            <h3 style="color: {score_color}; margin: 0;">🧪 {health['name']}</h3>
            <h2 style="color: {score_color}; margin: 5px 0;">Health Score: {health['score']}/100 (Grade {health['grade']})</h2>
            <ul style="color: #e5e7eb; margin: 10px 0;">
                {''.join([f"<li>{factor}</li>" for factor in health['factors']])}
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    # Recommendations
    st.markdown("""
    <div class="section-header">
        <h2>💡 QA Improvement Recommendations</h2>
    </div>
    """, unsafe_allow_html=True)
    
    recommendations = []
    
    for _, pipeline in qa_pipelines.iterrows():
        name = pipeline['display_name']
        success_rate = pipeline['success_rate']
        duration = pipeline['avg_build_duration_min']
        
        if success_rate < 50:
            recommendations.append(f"🔧 **{name}**: Investigate test failures and improve test stability")
        
        if duration > 240:  # > 4 hours
            recommendations.append(f"⚡ **{name}**: Consider test parallelization to reduce execution time")
        
        if pipeline['total_builds'] < 10:
            recommendations.append(f"📈 **{name}**: Increase test frequency to build confidence")
    
    if not recommendations:
        recommendations.append("🎉 **Excellent QA setup!** All pipelines are performing well.")
    
    for rec in recommendations:
        st.markdown(f"• {rec}")


def render_swift_enterprise_table(df):
    """
    Render SwiftEnterprise-style table with test execution metrics and date filtering.
    """
    st.markdown("""
    <div class="section-header">
        <h2>📊 SwiftEnterprise Test Execution Metrics</h2>
        <p>Comprehensive test execution data for all components and modules</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Date filtering section
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        # Default to last 30 days if no date range selected
        default_start_date = (datetime.now() - timedelta(days=30)).date()
        start_date = st.date_input(
            "📅 Start Date",
            value=default_start_date,
            help="Select start date for test execution data"
        )
    
    with col2:
        end_date = st.date_input(
            "📅 End Date",
            value=datetime.now().date(),
            help="Select end date for test execution data"
        )
    
    with col3:
        st.write("")
        st.write("")
        if st.button("🔄 Apply Date Filter", type="primary"):
            st.session_state.date_filter_applied = True
            st.rerun()
    
    # Convert dates to timezone-aware UTC timestamps for safe comparison
    start_datetime = datetime.combine(start_date, datetime.min.time())
    end_datetime = datetime.combine(end_date, datetime.max.time())
    start_ts_utc = pd.Timestamp(start_datetime, tz="UTC")
    end_ts_utc = pd.Timestamp(end_datetime, tz="UTC")
    
    # We will aggregate directly from build_test_results per job, filtering builds by timestamp
    # Group accumulator keyed by component name
    component_accumulator = {}
    
    # Define component patterns and their display names
    component_patterns = {
        'Nimble-E2E': ['nimble', 'e2e', 'end-to-end'],
        'SE-SM': ['se-sm', 'service-manager'],
        'SE-ALL': ['se-all', 'ewr', 'apm', 'br'],
        'PPM': ['ppm', 'project-portfolio'],
        'LP': ['lp', 'license-portal'],
        'RM': ['rm', 'resource-manager'],
        'LM': ['lm', 'licensing', 'licensing-module'],
        'TS': ['ts', 'test-suite'],
        'Onboarding': ['onboarding', 'onboard'],
        'Collab': ['collab', 'collaboration'],
        'Blox': ['blox']
    }
    
    # Initialize session state for date filter if not exists
    if 'date_filter_applied' not in st.session_state:
        st.session_state.date_filter_applied = False

    # Helper to resolve a component name for a job row
    def resolve_component_for_job(job_row):
        text_fields = [str(job_row.get('name', '')), str(job_row.get('description', '')), str(job_row.get('folder', ''))]
        for comp_name, pats in component_patterns.items():
            combined = "\n".join(text_fields)
            try:
                if pd.notna(combined) and pd.Series([combined]).str.contains('|'.join(pats), case=False, na=False).iloc[0]:
                    return comp_name
            except Exception:
                # Fallback manual check
                combined_lower = combined.lower()
                if any(pat.lower() in combined_lower for pat in pats):
                    return comp_name
        return None

    # Iterate jobs and aggregate builds within the date window
    for _, job in df.iterrows():
        build_results = job.get('build_test_results')
        if not build_results or not isinstance(build_results, list):
            continue

        comp = resolve_component_for_job(job)
        if comp is None:
            continue

        acc = component_accumulator.setdefault(comp, {
            'pass': 0,
            'fail': 0,
            'time_min': 0.0,
            'owner': 'Active',
            'any_disabled': False,
            'any_inactive': False,
        })

        # Status flags from job
        if job.get('is_disabled', False):
            acc['any_disabled'] = True
        if job.get('days_since_last_build', 0) > 30:
            acc['any_inactive'] = True

        for br in build_results:
            if not isinstance(br, dict):
                continue
            ts_ms = br.get('timestamp')
            if ts_ms is None:
                continue
            try:
                br_ts = pd.to_datetime(ts_ms, unit='ms', utc=True)
            except Exception:
                continue

            # Apply date window if user applied filter; otherwise include all
            if st.session_state.get('date_filter_applied', False):
                if not (start_ts_utc <= br_ts <= end_ts_utc):
                    continue

            acc['pass'] += int(br.get('passed_scenarios', 0))
            acc['fail'] += int(br.get('failed_scenarios', 0))
            acc['time_min'] += float(br.get('duration', 0) or 0) / (1000 * 60)

    # Convert accumulator to list rows and finalize owner status overrides
    component_data = []
    for comp_name, acc in component_accumulator.items():
        owner = 'Active'
        if comp_name in ['Onboarding', 'Collab']:
            owner = 'Decommissioned'
        elif comp_name in ['Blox']:
            owner = 'WIP'
        elif acc['any_disabled']:
            owner = 'Disabled'
        elif acc['any_inactive']:
            owner = 'Inactive'

        total_exec = acc['pass'] + acc['fail']
        component_data.append({
            'Tool': 'Selenium',
            'Inventory Name': comp_name,
            'Owner': owner,
            'Pass': acc['pass'],
            'Fail': acc['fail'],
            'Total': total_exec,
            'Total Time (min)': round(acc['time_min'], 1)
        })
    
    # Sort by total executions (descending)
    component_data.sort(key=lambda x: x['Total'], reverse=True)
    
    # Create the table
    if component_data:
        # Convert to DataFrame for better display
        table_df = pd.DataFrame(component_data)
        
        # Display the table with custom styling
        st.markdown("### 📋 Test Execution Summary")
        
        # Create a styled table
        st.dataframe(
            table_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Tool": st.column_config.TextColumn("Tool", width="medium"),
                "Inventory Name": st.column_config.TextColumn("Inventory Name", width="large"),
                "Owner": st.column_config.TextColumn("Owner", width="medium"),
                "Pass": st.column_config.NumberColumn("Pass", width="small"),
                "Fail": st.column_config.NumberColumn("Fail", width="small"),
                "Total": st.column_config.NumberColumn("Total", width="small"),
                "Total Time (min)": st.column_config.NumberColumn("Total Time (min)", width="medium")
            }
        )
        
        # Summary statistics
        total_pass_all = sum(row['Pass'] for row in component_data)
        total_fail_all = sum(row['Fail'] for row in component_data)
        total_executions_all = sum(row['Total'] for row in component_data)
        total_time_all = sum(row['Total Time (min)'] for row in component_data)
        
        # Calculate overall pass rate
        overall_pass_rate = (total_pass_all / total_executions_all * 100) if total_executions_all > 0 else 0
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Executions", total_executions_all)
        
        with col2:
            st.metric("Overall Pass Rate", f"{overall_pass_rate:.1f}%")
        
        with col3:
            st.metric("Total Time", f"{total_time_all:.1f} min")
        
        # Date range info
        if st.session_state.get('date_filter_applied', False):
            st.info(f"📅 Data filtered for period: {start_date} to {end_date}")
        else:
            st.info("📅 Showing all available data. Use date filters above to narrow down the view.")
        
        # Export functionality
        csv_data = table_df.to_csv(index=False)
        dl_col, chat_col = st.columns([0.5, 0.5])
        with dl_col:
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"swift_enterprise_metrics_{start_date}_{end_date}.csv",
                mime="text/csv"
            )
        with chat_col:
            if st.button("💬 Send Summary to Google Chat", use_container_width=True):
                # Build HTML-formatted summary for Google Chat cardsV2 (supports basic HTML in textParagraph)
                subtitle = (
                    f"{start_date} to {end_date}" if st.session_state.get('date_filter_applied', False)
                    else "All Data"
                )
                overall_html = (
                    f"<b>Overall</b>: Total Executions <b>{total_executions_all}</b>, "
                    f"Pass Rate <b>{overall_pass_rate:.1f}%</b>, Time <b>{total_time_all:.1f} min</b>"
                )
                comp_lines = ["<b>By Component</b>:"]
                for _, r in table_df.iterrows():
                    comp_lines.append(
                        f"&nbsp;&nbsp;• <b>{r['Inventory Name']}</b>: Pass {int(r['Pass'])}, "
                        f"Fail {int(r['Fail'])}, Total {int(r['Total'])}, Time {r['Total Time (min)']} min"
                    )
                card_html = overall_html + "<br/>" + "<br/>".join(comp_lines)

                payload = {
                    "cardsV2": [
                        {
                            "cardId": "swift_enterprise_summary",
                            "card": {
                                "header": {
                                    "title": "SwiftEnterprise Test Execution Summary",
                                    "subtitle": subtitle
                                },
                                "sections": [
                                    {
                                        "widgets": [
                                            {"textParagraph": {"text": card_html}}
                                        ]
                                    }
                                ]
                            }
                        }
                    ]
                }
                webhook_url = (
                    "https://chat.googleapis.com/v1/spaces/AAAAXUAHCyE/messages?key="
                    "AIzaSyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI&token=fARh2Cw9S65TAlt_lbH9ujCq7Dc-"
                    "_JRkr-5Zi9b0J2U"
                )
                try:
                    with st.spinner("Sending summary to Google Chat..."):
                        resp = requests.post(webhook_url, json=payload, timeout=20)
                        if 200 <= resp.status_code < 300:
                            st.success("✅ Summary sent to Google Chat")
                        else:
                            st.error(f"Failed to send to Chat: {resp.status_code} {resp.text}")
                except Exception as e:
                    st.error(f"Error sending to Google Chat: {e}")
        
    else:
        st.warning("⚠️ No component data found. This might be due to:")
        st.markdown("""
        - No jobs matching the component patterns
        - No test results available in the selected date range
        - Data structure differences from expected format
        """)
        
        # Show raw data for debugging
        if st.checkbox("🔍 Show raw data for debugging"):
            st.write("Raw filtered data:")
            st.write(filtered_df[['name', 'folder', 'description', 'last_build_date']].head(10))
