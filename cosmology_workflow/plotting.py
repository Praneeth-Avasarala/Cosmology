import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
from astropy.coordinates import SkyCoord
import astropy.units as u

# mpl.style.use('seaborn-v0_8-bright')

# mpl.rc({
#     'font.family': 'san-serif',
#     "font.sans-serif": 'Computer Modern Sans Serif',
#     "font.weight": 'medium',
#     'font.size'   : 16,
#     'xtick.direction': 'in',
#     'ytick.direction': 'in',
#     'text.usetex': False,
#     'axes.labelsize': 'large',
#     'axes.formatter.use_mathtext': True,
#     'xtick.labelsize': 48,
#     'axes.labelsize': 'large',
#     'axes.edgecolor': 'k',
#     'axes.facecolor': 'k',
#     'mathtext.fontset': 'Computer Modern Sans Serif',
#     'mathtext.rm': 'Computer Modern Sans Serif',
#     'mathtext.sf': 'Computer Modern Sans Serif',
#     'mathtext.tt': 'Computer Modern Sans Serif'
# })

# mpl.rcParams['agg.path.chunksize'] = 100000
# mpl.style.reload_library()
# plt.rcParams['font.family'] = 'sans-serif'

def apply_space_style(fig, ax, cbar=None, cbar_title=None):
    
    fig.patch.set_facecolor("black")
    ax.set_facecolor("black")

    ax.tick_params(
        colors="white",
        which="both"
    )

    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")

    if hasattr(ax, "zaxis"):
        ax.zaxis.label.set_color("white")

    ax.title.set_color("white")

    for spine in ax.spines.values():
        spine.set_color("white")

    if cbar is not None:
        
        text_color = "white"

        cbar.set_label(f"{cbar_title}", color=text_color)
        
        
        cbar.ax.yaxis.set_tick_params(color=text_color, labelcolor=text_color)
        
        
        cbar.outline.set_edgecolor(text_color)

        return fig, ax, cbar

    else:

        return fig, ax

#def plot_scatter(data, axis=0):
    
#    if data.shape[axis] == 2:
#        print('hello')

#    if data.shape[axis] == 3:
#        print('hello')

#    val = 1

#    return val

    

# def histogram(data, axis=0):
    

def set_polar_labels(ax, rlabel, theta_label, theta_lim= [0, 180], rmax: float = None):
    """Function for labelling polar plots """
    ax.set_thetamin(theta_lim[0])
    ax.set_thetamax(theta_lim[1])
    if rmax is not None:
        ax.set_rmax(rmax)

    ax.set_xlabel(rlabel, )
    ax.set_ylabel(theta_label, rotation=6)
    
    ax.grid(True)
    return ax


def ra_dec_2_theta_phi(ra,dec):
    """
    Function to convert the ra and dec into theta and phi

    Parameters
    ----------
    ra :: arr, float
        The array with the ra of the points
    dec :: arr, float
        The array with the dec of the points
    """
    c = SkyCoord(ra=ra, dec=dec, frame='icrs', unit=u.deg)
    phi, theta = c.ra.wrap_at(180*u.deg).radian, 0.5 * np.pi - c.dec.radian
    return theta, phi
