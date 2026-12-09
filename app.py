
import streamlit as st
import pandas as pd

from database import (
    create_tables,
    load_data,
    save_dakar_data,
    save_gaaraas_data
)

from import_csv import import_csv_files
from cleaning import clean_data
from scrapers.selenium_scraper import scrape_website


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Car Data Collection",
    page_icon="🚗",
    layout="wide"
)


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

create_tables()
import_csv_files()


# --------------------------------------------------
# APPLICATION TITLE
# --------------------------------------------------

st.title("🚗 Car Data Collection Platform")

st.write(
    "A platform for collecting, storing, cleaning "
    "and analyzing vehicle data from Dakar-Auto and Gaaraas."
)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a section",
    [
        "No-Code Data",
        "Live Web Scraping",
        "Dashboard",
        "Evaluation Forms"
    ]
)


# --------------------------------------------------
# NO-CODE DATA SECTION
# --------------------------------------------------

if page == "No-Code Data":

    st.header("No-Code Data Collection")

    st.write(
        "This section displays the raw datasets collected "
        "using the Web Scraper Chrome extension."
    )

    source = st.selectbox(
        "Choose a website",
        [
            "Dakar-Auto",
            "Gaaraas"
        ]
    )

    if source == "Dakar-Auto":

        table_name = "raw_dakar_auto"

    else:

        table_name = "raw_gaaraas"

    df = load_data(table_name)

    if not df.empty:

        st.success(
            f"{len(df)} records loaded successfully."
        )

        st.subheader("Dataset Preview")

        st.dataframe(
            df,
            use_container_width=True
        )

        st.subheader("Dataset Information")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Number of records",
                len(df)
            )

        with col2:

            st.metric(
                "Number of columns",
                len(df.columns)
            )

        # Download only No-Code data
        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Raw CSV",
            data=csv,
            file_name=f"{source.lower().replace('-', '_')}_raw.csv",
            mime="text/csv"
        )

    else:

        st.warning(
            "No data found. Check that the CSV files are present "
            "in the data folder and contain records."
        )


# --------------------------------------------------
# LIVE SELENIUM SCRAPING SECTION
# --------------------------------------------------

elif page == "Live Web Scraping":

    st.header("Live Web Scraping")

    st.write(
        "Collect vehicle data directly from the selected website "
        "using Selenium."
    )

    source = st.selectbox(
        "Select the website",
        [
            "Dakar-Auto",
            "Gaaraas"
        ]
    )

    limit = st.number_input(
        "Number of records to collect",
        min_value=1,
        max_value=1000,
        value=100,
        step=10
    )

    max_pages = st.number_input(
        "Maximum number of pages to visit",
        min_value=1,
        max_value=100,
        value=10
    )

    if st.button("Start Scraping"):

        with st.spinner(
            "Collecting vehicle data... Please wait."
        ):

            try:

                # Execute Selenium scraper
                results = scrape_website(
                    source,
                    int(limit),
                    int(max_pages)
                )

                if results:

                    # Convert results to DataFrame
                    df = pd.DataFrame(results)

                    # Clean collected data
                    df = clean_data(df)

                    if not df.empty:

                        # Save results in database
                        if source == "Dakar-Auto":

                            save_dakar_data(
                                df.to_dict("records")
                            )

                        else:

                            save_gaaraas_data(
                                df.to_dict("records")
                            )

                        # Save latest results in session
                        st.session_state[
                            "latest_scraped_data"
                        ] = df

                        st.session_state[
                            "latest_source"
                        ] = source

                        st.success(
                            f"{len(df)} cleaned records collected "
                            "and saved."
                        )

                    else:

                        st.warning(
                            "No valid records remained after cleaning."
                        )

                else:

                    st.warning(
                        "No records were collected. "
                        "Check the website URL and CSS selectors."
                    )

            except Exception as e:

                st.error(
                    f"Scraping error: {e}"
                )

    # Display latest scraping results
    if "latest_scraped_data" in st.session_state:

        st.subheader("Latest Scraping Results")

        st.write(
            f"Website: {st.session_state['latest_source']}"
        )

        st.dataframe(
            st.session_state["latest_scraped_data"],
            use_container_width=True
        )

        st.info(
            "Selenium results are stored in the database "
            "and displayed here. Only No-Code raw data "
            "is downloadable from this application."
        )


# --------------------------------------------------
# DASHBOARD SECTION
# --------------------------------------------------

elif page == "Dashboard":

    st.header("Vehicle Data Dashboard")

    st.write(
        "Explore and analyze the cleaned data collected "
        "through Selenium."
    )

    dashboard_source = st.selectbox(
        "Select dataset",
        [
            "Dakar-Auto",
            "Gaaraas"
        ]
    )

    if dashboard_source == "Dakar-Auto":

        table_name = "dakar_auto"

    else:

        table_name = "gaaraas"

    df = load_data(table_name)

    if not df.empty:

        # Convert numeric columns
        for column in ["price", "year", "mileage"]:

            if column in df.columns:

                df[column] = pd.to_numeric(
                    df[column],
                    errors="coerce"
                )

        st.subheader("Dataset Overview")

        # KPI metrics
        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Total vehicles",
                len(df)
            )

        with col2:

            average_price = (
                df["price"].mean()
                if "price" in df.columns
                else None
            )

            st.metric(
                "Average price",
                f"{average_price:,.0f}"
                if pd.notna(average_price)
                else "N/A"
            )

        with col3:

            average_year = (
                df["year"].mean()
                if "year" in df.columns
                else None
            )

            st.metric(
                "Average year",
                f"{average_year:.0f}"
                if pd.notna(average_year)
                else "N/A"
            )

        st.divider()

        # Filters
        st.subheader("Filters")

        col1, col2 = st.columns(2)

        if "brand" in df.columns:

            brands = sorted(
                df["brand"].dropna().unique().tolist()
            )

            with col1:

                selected_brands = st.multiselect(
                    "Filter by brand",
                    brands,
                    default=brands,
                    key=f"dashboard_brands_{dashboard_source}"
                )

                df = df[
                    df["brand"].isin(selected_brands)
                ]

        if "year" in df.columns:

            years = sorted(
                df["year"].dropna().unique().tolist()
            )

            if years:

                with col2:

                    selected_years = st.multiselect(
                        "Filter by year",
                        years,
                        default=years,
                        key=f"dashboard_years_{dashboard_source}"
                    )

                    df = df[
                        df["year"].isin(selected_years)
                    ]

        st.divider()

        st.subheader("Data Analysis")

        # Price distribution
        if "price" in df.columns:

            st.write("### Price Distribution")

            price_data = df["price"].dropna()

            if not price_data.empty:

                st.bar_chart(
                    price_data.value_counts(
                        bins=10
                    ).sort_index()
                )

            else:

                st.info("No valid price data available.")

        # Brand distribution
        if "brand" in df.columns:

            st.write("### Vehicles by Brand")

            brand_counts = df["brand"].value_counts()

            st.bar_chart(
                brand_counts
            )

        # Year distribution
        if "year" in df.columns:

            st.write("### Vehicles by Year")

            year_counts = (
                df["year"]
                .dropna()
                .value_counts()
                .sort_index()
            )

            st.bar_chart(
                year_counts
            )

        # Mileage analysis
        if "mileage" in df.columns:

            st.write("### Mileage Statistics")

            col1, col2, col3 = st.columns(3)

            mileage = df["mileage"].dropna()

            with col1:

                st.metric(
                    "Average mileage",
                    f"{mileage.mean():,.0f}"
                    if not mileage.empty
                    else "N/A"
                )

            with col2:

                st.metric(
                    "Minimum mileage",
                    f"{mileage.min():,.0f}"
                    if not mileage.empty
                    else "N/A"
                )

            with col3:

                st.metric(
                    "Maximum mileage",
                    f"{mileage.max():,.0f}"
                    if not mileage.empty
                    else "N/A"
                )

        # Additional characteristics
        st.divider()

        st.subheader("Vehicle Characteristics")

        characteristics = [
            "transmission",
            "fuel_type",
            "condition",
            "gearbox_type",
            "region",
            "vehicle_category"
        ]

        available_characteristics = [
            column
            for column in characteristics
            if column in df.columns
        ]

        if available_characteristics:

            selected_characteristic = st.selectbox(
                "Choose a characteristic",
                available_characteristics
            )

            characteristic_counts = (
                df[selected_characteristic].value_counts()
            )

            st.bar_chart(
                characteristic_counts
            )

        st.divider()

        st.subheader("Filtered Dataset")

        st.dataframe(
            df,
            use_container_width=True
        )

    else:

        st.warning(
            "No Selenium data available. "
            "Run a scraping operation first."
        )


# --------------------------------------------------
# EVALUATION FORMS
# --------------------------------------------------

elif page == "Evaluation Forms":

    st.header("Project Evaluation Forms")

    st.write(
        "Please complete the following forms "
        "to provide feedback on the application."
    )

    st.subheader("KoboToolbox Form")

    st.link_button(
        "Open KoboToolbox Form",
        "https://ee.kobotoolbox.org/x/SJREKdZ8"
    )

    st.divider()

    st.subheader("Google Forms")

    st.link_button(
        "Open Google Form",
        "https://docs.google.com/forms/d/e/1FAIpQLSeD3DnkByveKMH7x_w8jmqG1ggaylP3OQDmdJQ5M8RR1NC1ig/viewform?usp=dialog"
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.sidebar.divider()

st.sidebar.caption(
    "Car Data Collection Project"
)

st.sidebar.caption(
    "Dakar-Auto | Gaaraas"
)
