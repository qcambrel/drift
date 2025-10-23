import numpy as np
import cartopy.crs as ccrs
import matplotlib.pyplot as plt

class WindsPlotter:
    def __init__(self, data, action="imshow", proj=ccrs.PlateCarree(), transform=ccrs.PlateCarree()):
        self.data = data
        self.proj = proj
        self.action = action
        self.transform = transform
        self.available = ("imshow", "pcolormesh", "contourf")
        self.lons = np.linspace(-180, 180, 360)
        self.lats = np.linspace(-90, 90, 180)

    def render(self, features=None):
        """
        Plot the data using the specified plot type and projection.
        """
        try:
            self.fig, self.ax = plt.subplots(subplot_kw={"projection": self.proj})
            self.fig.set_dpi(1500)
        except Exception as e:
            raise Exception(f"Error creating figure: {e}")

        match self.action:
            case "imshow":
                self.ax.imshow(self.data, transform=self.transform, interpolation="nearest", extent=(-180, 180, -90, 90))
            case "pcolormesh":
                X, Y = np.meshgrid(self.lons, self.lats)
                self.ax.pcolormesh(X, Y, self.data, transform=self.transform)
            case "contourf":
                self.ax.contourf(self.lons, self.lats, self.data, transform=self.transform)
            case _:
                raise ValueError(f"Plotting action {self.ptype} not available, available actions are {self.available}")
    