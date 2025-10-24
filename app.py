import os
import yaml
import datetime
import earthaccess
import numpy as np
import streamlit as st
import cartopy.crs as ccrs
from PIL import Image
from plotting import plots
from metrics import comparison

def download_data(short_name: str, start_date: str, end_date: str) -> None:
    """
    Download data from EarthAccess using the specified short name and date range.
    """
    results = earthaccess.search_data(
        short_name=short_name,
        temporal=(start_date, end_date)
    )
    earthaccess.download(results[0], local_path="data")

def render_images(plotter: plots.Plotter, action1: str, action2: str, image_title1: str, image_title2: str, features: bool = False) -> None:
    """
    Render two images using the specified plotter and data.
    """
    plotter.render(image_title1, action1, features)
    plotter.render(image_title2, action2, features)


with st.sidebar:
    st.title("Drift")

    earthaccess.login()

    try:
        os.mkdir("data")
    except FileExistsError:
        pass

    try:
        os.mkdir("images")
    except FileExistsError:
        pass

    selected_dataset = st.selectbox(
        "Which dataset would you like to evaluate?",
        ("10-m winds")
    )

    with open("observations.yml", "r") as f:
        observations = yaml.safe_load(f)

    date_min = "19930102"
    date_max = "20241231"

    selected_date = st.date_input(
        "Select a date",
        datetime.date(int(date_min[:4]), int(date_min[4:6]), int(date_min[6:])),
        min_value=datetime.date(int(date_min[:4]), int(date_min[4:6]), int(date_min[6:])),
        max_value=datetime.date(int(date_max[:4]), int(date_max[4:6]), int(date_max[6:])),
    )

    start_date = f"{selected_date.year}-{selected_date.month:02d}-{selected_date.day:02d}"
    end_date = start_date
    
    match selected_dataset:
        case "10-m winds":
            short_name = observations["10-m winds"]["short name"]
        case _:
            st.write("No dataset selected")

    st.button("Download", on_click=download_data, args=(short_name, start_date, end_date))

    data_to_plot = st.selectbox(
        "Which data would you like to plot?",
        tuple(os.listdir("data"))
    )

    plot_action1 = st.selectbox(
        "Which method would you like to use for the first image?",
        ("imshow", "pcolormesh", "contourf")
    )

    image_title1 = st.text_input(
        "Enter a title for the first image",
        "image1"
    )

    plot_action2 = st.selectbox(
        "Which method would you like to use for the second image?",
        ("imshow", "pcolormesh", "contourf")
    )

    image_title2 = st.text_input(
        "Enter a title for the second image",
        "image2"
    )

    plot_args = (None, None, None, None, None)
    
    if st.button("Initialize"):
        match selected_dataset:
            case "10-m winds":
                data = plots.process_winds(f"data/{data_to_plot}")
                st.write(data.shape)
                st.write(data.min())
                st.write(data.max())
                plotter = plots.WindsPlotter(data, proj=ccrs.PlateCarree(), transform=ccrs.PlateCarree())
            case _:
                st.write("No dataset selected")
    
        plot_args = (plotter, plot_action1, plot_action2, image_title1, image_title2)
        
    compare = st.button("Plot", on_click=render_images, args=plot_args, kwargs={"features": False})

if compare:
    img1 = Image.open(f"images/{image_title1}.png")
    img2 = Image.open(f"images/{image_title2}.png")

    c1, c2 = st.columns(2)
    c1.image(img1)
    c2.image(img2)

    result = comparison.compare_images(img1, img2)

    ssim_value = result["ssim"]
    psnr_value = result["psnr"]

    st.write(f"SSIM: {ssim_value}")
    st.write(f"PSNR: {psnr_value}")
    
