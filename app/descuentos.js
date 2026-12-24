const DESCUENTOS = {
  "version": "2026-12-24",
  "moneda": "COP",
  "aviso": "Estimación a partir de costos de reparación publicados. No es un descuento medido en ventas reales.",
  "gama": {
    "regla": "Según el valor estimado sin daños: hasta 60 millones económica, hasta 135 media, más de 135 alta. El costo se interpola entre los precios de referencia.",
    "cortes": [
      60000000,
      135000000
    ],
    "precio_referencia": {
      "economica": 40000000,
      "media": 90000000,
      "alta": 200000000
    }
  },
  "tope": 0.3,
  "varias_fotos": "Los daños no se suman entre fotos: por cada clase cuenta la foto donde más cuestan.",
  "clases": {
    "lamp-broken": {
      "nombre": "Farola rota",
      "arreglo": "Cambiar una farola",
      "respaldo": "bueno",
      "maximo": 4,
      "fuentes": [
        "cesvi_2018",
        "cesvi_2024_11",
        "cesvi_2024_09",
        "espectador",
        "c3_autopartes"
      ],
      "costos": {
        "economica": {
          "bajo": 500000,
          "medio": 950000,
          "alto": 1700000
        },
        "media": {
          "bajo": 1200000,
          "medio": 2200000,
          "alto": 3800000
        },
        "alta": {
          "bajo": 3000000,
          "medio": 5100000,
          "alto": 9800000
        }
      }
    },
    "side-mirror-crack": {
      "nombre": "Espejo roto",
      "arreglo": "Cambiar un espejo completo",
      "respaldo": "bueno",
      "maximo": 2,
      "fuentes": [
        "cesvi_2018",
        "cesvi_2024_11",
        "cesvi_2024_09",
        "c3_autopartes",
        "c3_espejo"
      ],
      "costos": {
        "economica": {
          "bajo": 200000,
          "medio": 500000,
          "alto": 1300000
        },
        "media": {
          "bajo": 500000,
          "medio": 1100000,
          "alto": 2000000
        },
        "alta": {
          "bajo": 1200000,
          "medio": 2500000,
          "alto": 3800000
        }
      }
    },
    "glass-crack": {
      "nombre": "Vidrio roto",
      "arreglo": "Cambiar un vidrio, con instalación",
      "respaldo": "bueno",
      "maximo": 6,
      "fuentes": [
        "parabrisas_polarizados",
        "parabrisas_medellin",
        "cesvi_2018",
        "cesvi_2024_11"
      ],
      "costos": {
        "economica": {
          "bajo": 300000,
          "medio": 400000,
          "alto": 1600000
        },
        "media": {
          "bajo": 400000,
          "medio": 780000,
          "alto": 1800000
        },
        "alta": {
          "bajo": 750000,
          "medio": 1800000,
          "alto": 5200000
        }
      }
    },
    "flat-tire": {
      "nombre": "Llanta pinchada",
      "arreglo": "Cambiar una llanta, con montaje",
      "respaldo": "medio",
      "maximo": 4,
      "fuentes": [
        "batericars",
        "c3_llantas",
        "c3_autopartes"
      ],
      "costos": {
        "economica": {
          "bajo": 165000,
          "medio": 280000,
          "alto": 450000
        },
        "media": {
          "bajo": 220000,
          "medio": 450000,
          "alto": 700000
        },
        "alta": {
          "bajo": 600000,
          "medio": 900000,
          "alto": 2000000
        }
      }
    },
    "car-part-crack": {
      "nombre": "Pieza agrietada",
      "arreglo": "Reparar y pintar, o cambiar, un bumper",
      "respaldo": "medio",
      "maximo": 4,
      "fuentes": [
        "c3_parachoques",
        "c3_latoneria",
        "cesvi_2018",
        "cesvi_2024_11"
      ],
      "costos": {
        "economica": {
          "bajo": 350000,
          "medio": 700000,
          "alto": 1600000
        },
        "media": {
          "bajo": 450000,
          "medio": 1000000,
          "alto": 2300000
        },
        "alta": {
          "bajo": 650000,
          "medio": 1500000,
          "alto": 3500000
        }
      }
    },
    "scratch": {
      "nombre": "Rayón",
      "respaldo": "medio",
      "maximo": 6,
      "cortes_area": [
        0.01,
        0.05
      ],
      "fuentes": [
        "pitts",
        "c3_latoneria",
        "c3_parachoques"
      ],
      "gravedad": {
        "leve": {
          "arreglo": "Pulir",
          "costos": {
            "economica": {
              "bajo": 100000,
              "medio": 150000,
              "alto": 250000
            },
            "media": {
              "bajo": 120000,
              "medio": 200000,
              "alto": 300000
            },
            "alta": {
              "bajo": 150000,
              "medio": 300000,
              "alto": 500000
            }
          }
        },
        "moderada": {
          "arreglo": "Retocar la pintura de la zona",
          "costos": {
            "economica": {
              "bajo": 200000,
              "medio": 300000,
              "alto": 450000
            },
            "media": {
              "bajo": 250000,
              "medio": 400000,
              "alto": 500000
            },
            "alta": {
              "bajo": 350000,
              "medio": 500000,
              "alto": 800000
            }
          }
        },
        "severa": {
          "arreglo": "Pintar la pieza",
          "costos": {
            "economica": {
              "bajo": 350000,
              "medio": 500000,
              "alto": 800000
            },
            "media": {
              "bajo": 450000,
              "medio": 700000,
              "alto": 1200000
            },
            "alta": {
              "bajo": 650000,
              "medio": 1000000,
              "alto": 1500000
            }
          }
        }
      }
    },
    "deformation": {
      "nombre": "Abolladura",
      "respaldo": "medio",
      "maximo": 6,
      "cortes_area": [
        0.045,
        0.176
      ],
      "fuentes": [
        "c3_latoneria",
        "c3_golpes",
        "pitts",
        "cesvi_2018",
        "cesvi_2024_11",
        "cesvi_2024_09"
      ],
      "gravedad": {
        "leve": {
          "arreglo": "Sacar el golpe sin pintar",
          "costos": {
            "economica": {
              "bajo": 150000,
              "medio": 200000,
              "alto": 400000
            },
            "media": {
              "bajo": 150000,
              "medio": 300000,
              "alto": 500000
            },
            "alta": {
              "bajo": 200000,
              "medio": 400000,
              "alto": 800000
            }
          }
        },
        "moderada": {
          "arreglo": "Latonería y pintura de la pieza",
          "costos": {
            "economica": {
              "bajo": 400000,
              "medio": 800000,
              "alto": 1300000
            },
            "media": {
              "bajo": 600000,
              "medio": 1100000,
              "alto": 2000000
            },
            "alta": {
              "bajo": 800000,
              "medio": 1500000,
              "alto": 2500000
            }
          }
        },
        "severa": {
          "arreglo": "Latonería mayor o cambiar la pieza",
          "costos": {
            "economica": {
              "bajo": 1200000,
              "medio": 2200000,
              "alto": 4500000
            },
            "media": {
              "bajo": 1600000,
              "medio": 3200000,
              "alto": 5000000
            },
            "alta": {
              "bajo": 2500000,
              "medio": 5000000,
              "alto": 8000000
            }
          }
        }
      }
    }
  },
  "fuentes": {
    "cesvi_2018": {
      "titulo": "CESVI, cesta básica de hatchbacks",
      "fecha": "2018-12",
      "url": "https://www.revistaautocrash.com/wp-content/uploads/2018/12/CESTA_BASICA_COMPARATIVA_ED.52.pdf"
    },
    "cesvi_2024_09": {
      "titulo": "CESVI, Autocrash 74 (JMEV 2 y BYD Yuan Up)",
      "fecha": "2024-09-01",
      "url": "https://www.revistaautocrash.com/wp-content/uploads/2024/10/Autocrash-Ed-74.pdf"
    },
    "cesvi_2024_11": {
      "titulo": "CESVI, Autocrash 75 (Renault Arkana y Chevrolet Equinox EV)",
      "fecha": "2024-11-05",
      "url": "https://www.revistaautocrash.com/wp-content/uploads/2024/12/Autocrash-Edicion-75-.pdf"
    },
    "espectador": {
      "titulo": "El Espectador, costo promedio de farolas por marca",
      "fecha": "2024-11-07",
      "url": "https://www.elespectador.com/autos/esto-es-lo-que-debe-saber-sobre-la-reparacion-de-farolas-en-un-carro/"
    },
    "pitts": {
      "titulo": "Pitts, pintar una parte del carro",
      "fecha": "2026-02-18",
      "url": "https://pitts.app/es/blog/cuanto-cuesta-pintar-una-parte-del-carro-en-2026-y-por-que-los-rayones-pequenos-salen-caros-si-los-dejas"
    },
    "c3_latoneria": {
      "titulo": "C3 Care, latonería y pintura en Bogotá",
      "fecha": "2025-09-16",
      "url": "https://www.c3carecarcenter.com/blog/latoneria-y-pintura-bogota-precios/"
    },
    "c3_golpes": {
      "titulo": "C3 Care, reparación de golpes menores",
      "fecha": "2025-12-23",
      "url": "https://www.c3carecarcenter.com/blog/reparacion-de-golpes-menores/"
    },
    "c3_parachoques": {
      "titulo": "C3 Care, pintar un parachoques",
      "fecha": "2025-12-23",
      "url": "https://www.c3carecarcenter.com/blog/cuanto-cuesta-pintar-un-parachoques/"
    },
    "c3_autopartes": {
      "titulo": "C3 Care, robo de autopartes en Bogotá",
      "fecha": "2026-04-16",
      "url": "https://www.c3carecarcenter.com/blog/micro-robo-autopartes-bogota-calles/"
    },
    "c3_espejo": {
      "titulo": "C3 Care, espejo de Chevrolet Sail",
      "fecha": "2025-11-11",
      "url": "https://www.c3carecarcenter.com/blog/precio-espejo-retrovisor-chevrolet-sail/"
    },
    "c3_llantas": {
      "titulo": "C3 Care, cambio de llantas en Bogotá",
      "fecha": "2026-01-20",
      "url": "https://www.c3carecarcenter.com/blog/cuanto-cuesta-cambio-de-llantas-bogota/"
    },
    "parabrisas_polarizados": {
      "titulo": "Parabrisas y Polarizados, Medellín",
      "fecha": "2026",
      "url": "https://parabrisasypolarizados.com/cambio-parabrisas-medellin/"
    },
    "parabrisas_medellin": {
      "titulo": "Parabrisas Medellín",
      "fecha": "2025-08-14",
      "url": "https://parabrisasmedellin.com/"
    },
    "batericars": {
      "titulo": "Batericars, precios desde por rin",
      "fecha": "consultado 2026-12-24",
      "url": "https://www.batericars.co/llantas/rin-16/"
    }
  }
};
if (typeof module !== 'undefined') module.exports = DESCUENTOS;
