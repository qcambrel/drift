import numpy as np
import netCDF4 as nc4
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
from abc import ABC, abstractmethod

class Plotter(ABC):
    @abstractmethod
    def render(self, title, features=None):
        pass

class WindsPlotter(Plotter):
    def __init__(self, data, proj=ccrs.PlateCarree(), transform=ccrs.PlateCarree()):
        self.data = data
        self.proj = proj
        self.transform = transform
        self.available = ("imshow", "pcolormesh", "contourf")
        self.lons = np.linspace(-180, 180, data.shape[1])
        self.lats = np.linspace(-90, 90, data.shape[0])

    def render(self, title, action, features=None):
        """
        Plot the data using the specified plot type and projection.
        """
        try:
            self.fig = plt.figure(dpi=1500)
            self.ax = plt.axes(projection=self.proj)
        except Exception as e:
            raise Exception(f"Error creating figure: {e}")

        plt.axis("off")

        match action:
            case "imshow":
                self.ax.imshow(self.data, transform=self.transform, interpolation="nearest", extent=(-180, 180, -90, 90))
            case "pcolormesh":
                X, Y = np.meshgrid(self.lons, self.lats)
                self.ax.pcolormesh(X, Y, self.data, transform=self.transform)
            case "contourf":
                self.ax.contourf(self.lons, self.lats, self.data, transform=self.transform)
            case _:
                raise ValueError(f"Plotting action {self.action} not available, available actions are {self.available}")
        
        plt.savefig(f"images/{title}", bbox_inches="tight", pad_inches=0)
        plt.close()
    
def process_winds(infile):
    dataset = nc4.Dataset(infile)
    uwnd = dataset.variables["uwnd"][:][0].data
    vwnd = dataset.variables["vwnd"][:][0].data
    u = np.ma.masked_where(uwnd == -9999, uwnd)
    v = np.ma.masked_where(vwnd == -9999, vwnd)
    w = np.sqrt(u**2 + v**2)
    return w
