from PySide6.QtWidgets import QWidget, QScrollArea, QVBoxLayout, QLabel, QHBoxLayout, QSizePolicy, QPushButton, QSpacerItem, QFrame, QFileDialog
from PySide6.QtCore import Qt, QRectF, QSize
from PySide6.QtGui import QIcon, QColor, QPixmap, QFontMetrics, QPainterPath, QPainter, QFont
from PySide6.QtWidgets import QGraphicsDropShadowEffect
from PySide6.QtCore import QStandardPaths
from core.constants import DEFAULT_PROCESS_CONFIG
from core.utils import resource_path
from views.dialog_new_analysis import NewAnalysisDialog
import json
from views.dialog_new_analysis import AnalysisData
import os
import shutil
from datetime import datetime
import uuid
from PySide6.QtWidgets import QGridLayout

class TarjetaLogo(QLabel):
    def __init__(self, ruta_imagen):
        super().__init__()
        # Estilo: Fondo blanco, borde suave y esquinas redondeadas
        self.setStyleSheet("""
            background-color: white;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 5px;
        """)
        self.setFixedSize(90, 80) # Tamaño fijo para uniformidad
        self.setAlignment(Qt.AlignCenter)
        
        # Cargar y escalar imagen
        pixmap = QPixmap(ruta_imagen)
        if not pixmap.isNull():
            self.setPixmap(pixmap.scaled(
                70, 70, Qt.KeepAspectRatio, Qt.SmoothTransformation
            ))
        else:
            self.setText("Logo") # Fallback si no encuentra la imagen

class SeccionInformativa(QWidget):
    def __init__(self, titulo, logos):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Título superior
        lbl_titulo = QLabel(titulo)
        lbl_titulo.setAlignment(Qt.AlignCenter)
        lbl_titulo.setStyleSheet("""
            color: #7f8c8d; 
            font-weight: bold; 
            font-size: 10px;
            letter-spacing: 1px;
        """)
        layout.addWidget(lbl_titulo)
        
        # Contenedor horizontal para los logos
        layout_logos = QHBoxLayout()
        layout_logos.setSpacing(10)
        layout_logos.addStretch() # Empuja logos al centro
        for img in logos:
            layout_logos.addWidget(TarjetaLogo(img))
        layout_logos.addStretch() # Empuja logos al centro
        
        layout.addLayout(layout_logos)

class VentanaFooter(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Footer Estilizado")
        self.setMinimumWidth(700)
        #self.setStyleSheet("background-color: #f4f7f6;") # Color de fondo suave
        
        # Layout principal horizontal
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(30, 20, 30, 20)
        
        # SECCIÓN IZQUIERDA
        izq = SeccionInformativa(
            "DESARROLLADO POR:",
            [resource_path(os.path.join("assets", "inictel-uni-logo.png")), 
             #resource_path(os.path.join("assets", "cesal-logo.png")),
             #resource_path(os.path.join("assets", "CITE_logo.jpg"))
             ] # Cambia por tus rutas
        )

        med = SeccionInformativa(
            "EN CONVENIO CON:",
            [resource_path(os.path.join("assets", "cesal-logo.png")), 
             #resource_path(os.path.join("assets", "cesal-logo.png")),
             #resource_path(os.path.join("assets", "CITE_logo.jpg"))
             ] # Cambia por tus rutas
        )

        # SEPARADOR VERTICAL (La mejor forma)
        linea = QFrame()
        linea.setFrameShape(QFrame.VLine)
        linea.setFrameShadow(QFrame.Plain)
        linea.setStyleSheet("color: #d1d1d1;") # Color de la línea
        linea.setFixedWidth(1)
        
        # SECCIÓN DERECHA
        der = SeccionInformativa(
            "FINANCIADO POR:",
            [resource_path(os.path.join("assets", "AECID_logo.svg"))] # Cambia por tu ruta
        )
        
        # Agregar al layout con proporciones
        main_layout.addWidget(izq, stretch=1)
        #main_layout.addWidget(linea)
        main_layout.addWidget(med)
        #main_layout.addWidget(linea)
        main_layout.addWidget(der, stretch=1)

def rounded_top_pixmap(image_path, radius, size):
    """Carga la imagen, la escala completa y le aplica solo esquinas superiores redondeadas."""
    # Escalar manteniendo toda la imagen visible
    pixmap = QPixmap(image_path).scaled(size.width(), size.height(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    
    # Fondo transparente para que respete esquinas
    rounded = QPixmap(size)
    rounded.fill(Qt.transparent)

    painter = QPainter(rounded)
    painter.setRenderHint(QPainter.Antialiasing)

    # Crear path con solo esquinas superiores redondeadas
    path = QPainterPath()
    path.moveTo(0, radius)
    path.quadTo(0, 0, radius, 0)  # esquina sup. izq.
    path.lineTo(size.width() - radius, 0)
    path.quadTo(size.width(), 0, size.width(), radius)  # esquina sup. der.
    path.lineTo(size.width(), size.height())
    path.lineTo(0, size.height())
    path.closeSubpath()

    painter.setClipPath(path)

    # Centrar la imagen
    x = (size.width() - pixmap.width()) // 2
    y = (size.height() - pixmap.height()) // 2
    painter.drawPixmap(x, y, pixmap)
    painter.end()

    return rounded

class RoundedImageLabel(QLabel):
    def __init__(self, image_path, radius):
        super().__init__()

        self.image_path = image_path
        self.radius = radius

        self.setFixedSize(400, 180)

        self.setAlignment(Qt.AlignCenter)

        self.setStyleSheet("""
            background-color: black;
            border-top-left-radius: 8px;
            border-top-right-radius: 8px;
        """)

        self.setAutoFillBackground(True)

        pixmap = QPixmap(image_path)

        if not pixmap.isNull():
            self.setPixmap(
                rounded_top_pixmap(
                    image_path,
                    radius,
                    self.size()
                )
            )
        else:
            self.setPixmap(QPixmap())


class AnalysisCard(QWidget):
    def __init__(self, 
                 image_path, 
                 title, 
                 image_count, 
                 creation_date,
                 base_dir, 
                 on_click = None,
                 on_delete=None,  # nuevo callback 
                 parent = None):
        super().__init__()

        self.on_click = on_click
        self.on_delete = on_delete
        self.base_dir = base_dir
        self.setMinimumWidth(300)
        self.setMaximumWidth(400)

        self.setSizePolicy(
            QSizePolicy.Preferred,
            QSizePolicy.Fixed
        )

        # Layout principal
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        
        # Marco con borde
        frame = QFrame()
        frame.setObjectName("cardFrame")
        frame.setStyleSheet("""
            QFrame#cardFrame {
                background-color: black;
                border: 1px solid #dcdcdc;
                border-radius: 8px;
            }
            QFrame#cardFrame:hover {
                border: 1px solid #a0a0a0;
            }
        """)
        frame.setFixedHeight(300)
        frame_layout = QVBoxLayout(frame)
        frame_layout.setContentsMargins(0, 0, 0, 0)
        frame_layout.setSpacing(0)

        # --- Contenedor superior con imagen y botón borrar ---
        image_container = QWidget()
        image_container.setFixedSize(400, 180)

        image_layout = QGridLayout(image_container)
        image_layout.setContentsMargins(0, 0, 0, 0)
        image_layout.setSpacing(0)

        # Imagen de la parcela
        img_label = RoundedImageLabel(image_path, 8)
        img_label.setAlignment(Qt.AlignCenter)

        image_layout.addWidget(
            img_label,
            0, 0
        )

        # Botón de eliminar superpuesto
        delete_btn = QPushButton()

        delete_btn.setIcon(
            QIcon(
                resource_path(
                    os.path.join("assets", "trash.svg")
                )
            )
        )

        delete_btn.setIconSize(QSize(18, 18))
        delete_btn.setFixedSize(34, 34)
        delete_btn.setCursor(Qt.PointingHandCursor)

        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 220);
                border: none;
                border-radius: 10px;
                padding: 0px;
            }

            QPushButton:hover {
                background-color: #FEE2E2;
            }

            QPushButton:pressed {
                background-color: #FECACA;
            }
        """)

        delete_btn.clicked.connect(self.confirm_delete)

        # Ubicar el botón en la esquina superior derecha
        image_layout.addWidget(
            delete_btn,
            0, 0,
            Qt.AlignTop | Qt.AlignRight
        )

        # Agregar el contenedor de imagen a la tarjeta
        frame_layout.addWidget(image_container)
        
        #frame_layout.addWidget(top_frame)
        # --- Contenedor inferior con texto ---
        text_frame = QFrame()
        text_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-bottom-left-radius: 8px;
                border-bottom-right-radius: 8px;
            }
        """)
        text_layout = QVBoxLayout(text_frame)
        text_layout.setContentsMargins(16, 12, 16, 14)
        text_layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setWordWrap(True)
        title_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        title_label.setAlignment(Qt.AlignLeft)
        title_label.setMaximumWidth(380)
        # Calcular elipsis
        #fm = QFontMetrics(title_label.font())
        #elided_text = fm.elidedText(title, Qt.ElideRight, 120)  # 180 px de ancho máximo
        #title_label.setText(elided_text)

        # Tooltip para mostrar el texto completo
        #if elided_text != title:
        #    title_label.setToolTip(title)

        title_label.setStyleSheet("""
            color: black;
            font-size: 16px; 
            font-weight: bold; 
        """)

        text_layout.addWidget(title_label)
        ## Informacion Extra
        info_images_label = QLabel(f"{image_count} imágenes ")
        info_images_label.setStyleSheet("color: gray; font-size: 11px; font-weight: 600;")
        info_date_label = QLabel(f"Fecha de creacion: {creation_date}")
        info_date_label.setStyleSheet("color: gray; font-size: 11px; font-weight: 600;")

        text_layout.addWidget(info_images_label)
        text_layout.addWidget(info_date_label)
        frame_layout.addWidget(text_frame)
        #layout.addWidget(img_label)
        #layout.addWidget(text_frame)
        layout.addWidget(frame)

    def mousePressEvent(self, event):
        print("Ir a otro projecto")
        self.on_click(self.base_dir)
        super().mousePressEvent(event)

    # def confirm_delete(self):
    #     from PySide6.QtWidgets import QMessageBox
    #     reply = QMessageBox.question(
    #         None,
    #         "Confirmar eliminación",
    #         "¿Estás seguro de eliminar este análisis?",
    #         QMessageBox.Yes | QMessageBox.No
    #     )
    #     if reply == QMessageBox.Yes and self.on_delete:
    #         self.on_delete(self.base_dir)  # ejecutar callback para borrar
    #         print("Elminar Analisis")

    
    def confirm_delete(self):
        from PySide6.QtWidgets import QMessageBox
        
        # 1. Instanciamos el objeto en lugar de usar el método estático
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Confirmar eliminación")
        msg_box.setText("¿Estás seguro de eliminar este análisis?")
        msg_box.setIcon(QMessageBox.Icon.Warning) # Agrega un icono de advertencia nativo
        msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        # 2. Forzamos un estilo limpio para evitar la herencia oscura
        msg_box.setStyleSheet("""
            QMessageBox {
                background-color: #ffffff; /* Fondo blanco forzado */
            }
            QLabel {
                color: #1f2937; /* Texto gris muy oscuro/casi negro */
                font-size: 13px;
            }
            QPushButton {
                background-color: #f3f4f6;
                color: #1f2937;
                padding: 6px 16px;
                border-radius: 4px;
                border: 1px solid #d1d5db;
                min-width: 60px;
            }
            QPushButton:hover {
                background-color: #e5e7eb;
            }
        """)
        
        # 3. Ejecutamos el diálogo y capturamos la respuesta
        reply = msg_box.exec()
        
        if reply == QMessageBox.StandardButton.Yes and self.on_delete:
            self.on_delete(self.base_dir)
            print("Eliminar Analisis")
        

class AnalysisButton(QPushButton):

    def __init__(self, icon_path, title, description, parent=None):
        super().__init__(parent)

        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumWidth(0)
        self.setMaximumWidth(640)
        self.setFixedHeight(126)

        self.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )

        # Layout principal
        h_layout = QHBoxLayout(self)
        h_layout.setContentsMargins(24, 18, 20, 18)
        h_layout.setSpacing(20)

        # Icono
        self.icon_label = QLabel()

        self.icon_label.setPixmap(
            QIcon(icon_path).pixmap(38, 38)
        )

        self.icon_label.setFixedSize(64, 64)
        self.icon_label.setAlignment(Qt.AlignCenter)

        self.icon_label.setStyleSheet("""
            background-color: #DCEEDF;
            border-radius: 16px;
            padding: 0px;
        """)

        h_layout.addWidget(self.icon_label)

        # Texto
        text_layout = QVBoxLayout()
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(4)

        title_label = QLabel(title)
        title_label.setWordWrap(True)
        title_label.setStyleSheet("""
            QLabel {
                color: #103D2B;
                font-size: 22px;
                font-weight: bold;
                background: transparent;
                border: none;
            }
        """)

        description_label = QLabel(description)
        description_label.setWordWrap(True)
        description_label.setStyleSheet("""
            QLabel {
                color: #374151;
                font-size: 16px;
                font-weight: normal;
                background: transparent;
                border: none;
            }
        """)

        text_layout.addWidget(title_label)
        text_layout.addWidget(description_label)

        h_layout.addWidget(self.icon_label, 0, Qt.AlignVCenter)
        h_layout.addLayout(text_layout, 1)

        # Flecha a la derecha
        self.arrow_label = QLabel("→")
        self.arrow_label.setAlignment(Qt.AlignCenter)
        self.arrow_label.setFixedSize(52, 52)

        self.arrow_label.setStyleSheet("""
            background-color: white;
            color: #087B43;
            border: 1px solid #DCEEDF;
            border-radius: 16px;
            font-size: 28px;
            font-weight: bold;
        """)

        h_layout.addWidget(self.arrow_label)

        # Estilo general
        self.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF;
                border: 1px solid #D8E6DC;
                border-radius: 20px;
            }

            QPushButton:hover {
                background-color: #F7FBF8;
                border: 1px solid #B9D8C2;
            }

            QPushButton:pressed {
                background-color: #EDF5EF;
            }
        """)
        #self.setMinimumHeight(120)  # Altura mínima adecuada
        #self.setMinimumWidth(300)  # Ancho mínimo ajustado
        #self.adjustSize()
       
    def enterEvent(self, event):
        # self.title_label.setStyleSheet("""
        #     color: #00742E;
        #     background: transparent;
        # """)

        # self.icon_label.setStyleSheet("""
        #     background-color: #CAFFDD;
        #     border-radius: 14px;
        #     padding: 15px;
        #     margin-left: 15px;
        # """)

        super().enterEvent(event)


    def leaveEvent(self, event):
        # self.title_label.setStyleSheet("""
        #     color: #17382B;
        #     background: transparent;
        # """)

        # self.icon_label.setStyleSheet("""
        #     background-color: #DCEEDF;
        #     border-radius: 14px;
        #     padding: 15px;
        #     margin-left: 15px;
        # """)

        super().leaveEvent(event)

class CustomButton(QPushButton):
    def __init__(self, icon_path, title, description, parent=None):
        super().__init__(parent)

        # Layout horizontal para el icono y el texto
        h_layout = QHBoxLayout()
        h_layout.setContentsMargins(5, 5, 5, 5)  # Margen interno del botón
        h_layout.setSpacing(8)  # Reduce el espacio entre el icono y el texto

        # Icono en el lado izquierdo
        icon_label = QLabel()
        icon_label.setPixmap(QIcon(icon_path).pixmap(32, 32))  # Ajusta el tamaño del icono
        icon_label.setStyleSheet("padding-left: 10px; padding-right: 5px;")
        icon_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)  # Evita que se expanda
        h_layout.addWidget(icon_label)

        # Layout vertical para el título y la descripción
        text_layout = QVBoxLayout()
        text_layout.setSpacing(0)  # Reduce el espacio entre el título y la descripción
        text_layout.setAlignment(Qt.AlignCenter)
        title_label = QLabel(title)
        description_label = QLabel(description)

        # Establecer estilos y alineación
        title_label.setStyleSheet("color: black; font-size: 16px; font-weight: bold; padding: 0px 5px 0px 0px;")
        description_label.setStyleSheet("color: gray; font-size: 12px; padding: 0px 5px 0px 0px;")
        title_label.setAlignment(Qt.AlignLeft)
        description_label.setAlignment(Qt.AlignLeft)
        description_label.setWordWrap(True)
        description_label.setMaximumWidth(750)  # Ajusta este valor a lo que desees como máximo de ancho

        # Agregar el título y la descripción al layout vertical
        text_layout.addWidget(title_label)
        text_layout.addWidget(description_label)

        # Agregar el layout de texto al layout horizontal
        h_layout.addLayout(text_layout)

        # Configurar el layout del botón
        self.setLayout(h_layout)

        # Ajustar el tamaño del botón para que se acomode al contenido
        self.setMinimumHeight(100)  # Altura mínima adecuada
        self.setMinimumWidth(250)  # Ancho mínimo ajustado

        self.adjustSize()


APP_NAME = "Visor NDVI"
ORG_NAME = "Inicteluni"

class AppDataManager():
    def __init__(self, app_name = APP_NAME, org_name = ORG_NAME):
        self.app_name = app_name
        self.org_name = org_name
    
    def get_config_path(self):
        config_dir = QStandardPaths.writableLocation(QStandardPaths.AppConfigLocation)
         # 2. Verificar si existe, y si no, crearla (incluyendo carpetas padres si faltan)
        if not os.path.exists(config_dir):
            os.makedirs(config_dir, exist_ok=True)

        return os.path.join(config_dir, "recent_projects.json")
    
    def get_process_config_path(self):
        config_dir = QStandardPaths.writableLocation(QStandardPaths.AppConfigLocation)
        print("config_dir:", config_dir)
        # 2. Verificar si existe, y si no, crearla (incluyendo carpetas padres si faltan)
        if not os.path.exists(config_dir):
            os.makedirs(config_dir, exist_ok=True)
            
        return os.path.join(config_dir, "process_config.json")
    
    def load_recent_projects(self):
        config_path = self.get_config_path()
        if os.path.exists(config_path):
            with open(config_path,  "r") as f:
                return json.load(f)
        return []
    
    def load_process_config(self):
        config_path = self.get_process_config_path()
        if os.path.exists(config_path):
            with open(config_path,  "r") as f:
                return json.load(f)
        return None
    
    def update_process_config(self, new_process_config):
        process_config = self.load_process_config()
        if process_config:
            process_config.update(new_process_config)
            self.save_process_config(new_process_config)
        else:
            self.save_process_config(new_process_config)

    def save_process_config(self, process_config):
        config_path = self.get_process_config_path()
        with open(config_path, "w") as f:
            json.dump(process_config, f, indent = 4)

    def init_process_config(self):
        config_path = self.get_process_config_path()
        if not os.path.exists(config_path):
            with open(config_path, "w") as f:
                json.dump(DEFAULT_PROCESS_CONFIG, f, indent = 4)
            
    def save_recent_projects(self, projects):
        config_path = self.get_config_path()
        with open(config_path, "w") as f:
            json.dump(projects, f, indent = 4)
    
    def add_new_project(self, project_info):
        projects = self.load_recent_projects()
        self.save_recent_projects([project_info] + projects)


    def update_project_info(self, identifier_id, num_images):
        projects = self.load_recent_projects()

        for p in projects:
            if "identifier_id" not in p:
                continue

            if p["identifier_id"] == identifier_id:
                p["num_images"] == num_images or p["num_images"]
                break
        

class Home(QWidget):
    def __init__(self, main_window=None):
        super().__init__()

        self.appdata_manager = AppDataManager()
        self.main_window = main_window
        self.recient_projects = []

        # Fondo general
        self.setStyleSheet("""
            QWidget {
                font-family: 'Segoe UI';
                color: #17382B;
            }

            QLabel {
                background: transparent;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 22, 28, 24)
        layout.setSpacing(20)
        # ==================================================
        # BANNER PRINCIPAL
        # ==================================================
        banner = QFrame()
        banner.setObjectName("homeBanner")
        banner.setMinimumHeight(235)

        banner.setStyleSheet("""
            QFrame#homeBanner {
                background-color: #103C2B;
                border-radius: 18px;
            }
        """)

        banner_layout = QVBoxLayout(banner)
        banner_layout.setContentsMargins(32, 24, 32, 24)
        banner_layout.setSpacing(12)

        # Marca
        brand_layout = QHBoxLayout()
        brand_layout.setSpacing(14)

        leaf_icon = QLabel("❧")
        leaf_icon.setFixedSize(58, 58)
        leaf_icon.setAlignment(Qt.AlignCenter)
        leaf_icon.setStyleSheet("""
            background-color: #315D45;
            color: #C7E99C;
            border-radius: 14px;
            font-size: 42px;
        """)

        brand_name = QLabel("Visor NDVI")
        brand_name.setStyleSheet("""
            color: white;
            font-size: 32px;
            font-weight: bold;
        """)

        brand_layout.addWidget(leaf_icon)
        brand_layout.addWidget(brand_name)
        brand_layout.addStretch()

        banner_layout.addLayout(brand_layout)

        # Separador
        separator = QFrame()
        separator.setFixedHeight(1)
        separator.setStyleSheet(
            "background-color: #42634E; border: none;"
        )

        banner_layout.addWidget(separator)

        # Título
        banner_title = QLabel(
            "Análisis de vegetación por árbol"
        )

        banner_title.setStyleSheet("""
            color: white;
            font-size: 30px;
            font-weight: bold;
        """)

        banner_layout.addWidget(banner_title)

        # Descripción
        banner_description = QLabel(
            "Procesamiento de imágenes aéreas para obtener "
            "índices de vegetación individuales de árboles "
            "de palta Hass."
        )

        banner_description.setWordWrap(True)
        banner_description.setStyleSheet("""
            color: #D0DED4;
            font-size: 16px;
        """)

        banner_layout.addWidget(banner_description)

        # Indicadores
        indicators_layout = QHBoxLayout()
        indicators_layout.setSpacing(10)

        for text, background, color in [
            ("NDVI por árbol", "#087B43", "#FFFFFF"),
           # ("NDRE por árbol", "#315D45", "#FFFFFF"),
        ]:
            indicator = QLabel(text)
            indicator.setAlignment(Qt.AlignCenter)
            indicator.setStyleSheet(f"""
                background-color: {background};
                color: {color};
                border-radius: 16px;
                padding: 7px 15px;
                font-size: 14px;
                font-weight: bold;
            """)

            indicators_layout.addWidget(indicator)

        indicators_layout.addStretch()
        banner_layout.addLayout(indicators_layout)

        layout.addWidget(banner)

        # ==================================================
        # ACCIONES PRINCIPALES
        # ==================================================
        actions_layout = QHBoxLayout()

        # Eliminar los márgenes internos que desplazan las tarjetas
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(22)

        button_new = AnalysisButton(
            resource_path(os.path.join("assets", "new.svg")),
            "Nuevo Análisis de Parcela",
            "Configura un nuevo procesamiento y análisis "
            "de imágenes aéreas multiespectrales de una "
            "parcela de palta Hass."
        )

        button_new.clicked.connect(
            self.open_new_analysis_dialog
        )

        button_open = AnalysisButton(
            resource_path(os.path.join("assets", "open.svg")),
            "Abrir Análisis de Parcela",
            "Abre el análisis guardado de una parcela y "
            "revisa los resultados obtenidos del "
            "procesamiento de las imágenes."
        )

        button_open.clicked.connect(self.open_analysis)

        # Ambas tarjetas ocupan el mismo espacio disponible
        actions_layout.addWidget(button_new, 1)
        actions_layout.addWidget(button_open, 1)

        layout.addLayout(actions_layout)

        # ==================================================
        # ANÁLISIS RECIENTES
        # ==================================================
        recent_header = QHBoxLayout()

        recent_title = QLabel("Análisis Recientes")
        recent_title.setStyleSheet("""
            font-size: 23px;
            font-weight: bold;
            color: #17382B;
        """)

        recent_header.addWidget(recent_title)
        recent_header.addStretch()

        recent_container = QVBoxLayout()

        # Alinear con el banner y las tarjetas de acciones
        recent_container.setContentsMargins(0, 0, 0, 0)

        recent_container.setSpacing(12)

        recent_container.addLayout(recent_header)

        # Scroll horizontal de tarjetas
        self.scroll_area = QScrollArea()

        self.scroll_area.setMinimumHeight(340)
        self.scroll_area.setMaximumHeight(340)

        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )
        self.scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        self.scroll_area.setFrameShape(QFrame.NoFrame)

        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }

            QScrollBar:horizontal {
                background: #E7ECE8;
                height: 8px;
                border-radius: 4px;
                margin: 4px 0px;
            }

            QScrollBar::handle:horizontal {
                background: #A7B9AE;
                min-width: 35px;
                border-radius: 4px;
            }

            QScrollBar::handle:horizontal:hover {
                background: #6B8B76;
            }

            QScrollBar::add-line:horizontal,
            QScrollBar::sub-line:horizontal {
                width: 0px;
            }
        """)

        self.scroll_content = QWidget()
        self.scroll_content.setStyleSheet(
            "background: transparent;"
        )

        self.cards_layout = QHBoxLayout(self.scroll_content)

        self.cards_layout.setContentsMargins(5, 5, 5, 15)
        self.cards_layout.setSpacing(24)

        self.cards_layout.setAlignment(
            Qt.AlignLeft | Qt.AlignTop
        )
        self.scroll_area.setWidget(self.scroll_content)

        recent_container.addWidget(self.scroll_area)

        layout.addLayout(recent_container)

        # El espacio sobrante queda debajo de las tarjetas
        layout.addStretch(1)

        # ==================================================
        # INICIALIZACIÓN
        # ==================================================
        self.appdata_manager.init_process_config()

        self.refresh_cards()


    def refresh_cards(self):
        self.recient_projects = self.appdata_manager.load_recent_projects()#[:5]
        #self.recient_projects = self.recient_projects[1:]

        #self.appdata_manager.save_recent_projects(self.recient_projects)
        #print("recient_projects:", self.recient_projects)
        
        on_click_card = lambda path: self.load_analysis(path)
        
        def on_delete_card(base_dir):
            # Borrar del JSON
            projects = self.appdata_manager.load_recent_projects()
            projects = [p for p in projects if p["base_dir"] != base_dir]
            self.appdata_manager.save_recent_projects(projects)
            # Refrescar vista

            if os.path.exists(base_dir):
                try:
                    shutil.rmtree(base_dir)  # elimina carpeta completa
                    print(f"Carpeta eliminada: {base_dir}")
                except Exception as e:
                    print(f"Error eliminando carpeta {base_dir}: {e}")
            self.refresh_cards()

        
        self.cards_data = [ (self.get_card_image(data["base_dir"]), 
                             data['name'],
                             data['num_images'],
                             datetime.fromisoformat(data['creation_date']).strftime("%d/%m/%Y"),
                             data["base_dir"],
                             on_click_card,
                             on_delete_card
                             ) for data in self.recient_projects]
        
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        for data in self.cards_data:
            self.cards_layout.addWidget(AnalysisCard(*data))

    def get_card_image(self, base_dir):
        sumary_path = os.path.join(base_dir, "processing_sumary.json")
        if os.path.exists(sumary_path):
            processing_sumary = None
            with open(sumary_path, "r") as f:
                processing_sumary = json.load(f)
            
            if processing_sumary and "card_map" in processing_sumary:
                    return processing_sumary["card_map"]
        
        return resource_path(os.path.join("assets", "card_default.png"))
        
    def open_new_analysis_dialog(self):
        dialog = NewAnalysisDialog(self)
        
        def handle_finished_configure():
            
            base_dir = dialog.new_analysis_data_store.base_dir
            images_data = dialog.new_analysis_data_store.images_data
            name = dialog.new_analysis_data_store.name
            
            print("Actualizando details....")
            id_unico = str(uuid.uuid4())
            gsd_avg = dialog.new_analysis_data_store.gsd_avg
            alt_avg = dialog.new_analysis_data_store.alt_avg

            project_info = {
                    "name": name,
                    "identifier_id": id_unico,
                    "creation_date": datetime.now().isoformat(),
                    "num_images": len(images_data),
                    "base_dir": base_dir,
                    "gsd_avg": gsd_avg,
                    "alt_avg": alt_avg
                }
            
            fecha_formateada = ""
            hora_ampm = ""
            if len(images_data) > 0:
                exif_str = images_data[0]['datetime_original']
                dt = datetime.strptime(exif_str, "%Y:%m:%d %H:%M:%S")

                # Formatear al formato deseado
                fecha_formateada = dt.strftime("%d/%m/%Y")
                hora_ampm = dt.strftime("%I %p").lstrip("0")

            dialog.new_analysis_data_store.set_adquisition_date(fecha_formateada)
            
            self.main_window.update_analysis_data(dialog.new_analysis_data_store)
            
            project_info["adquisition_date"] = fecha_formateada
            project_info["hora_ampm"] = hora_ampm

            field_information = dialog.new_analysis_data_store.field_info
            
            config = {
                    "project_info": project_info,
                    "image_metatada": images_data,
                    "field_information": field_information
                }
            
            self.save_configure_analysis(base_dir, config)     

            self.appdata_manager.add_new_project(project_info)
            self.refresh_cards()

           
        
        dialog.finished_configure.connect(handle_finished_configure)

        dialog.exec()
    
    def save_configure_analysis(self, base_dir, data):
        import json
        with open(f"{base_dir}/config.json", "w") as f:
            json.dump(data, f, indent=4) 

    def load_local_process_config(self, path_dir):
        path = f"{path_dir}/processing_config.json"
        print("load_local_process_config path:", path)
        if not os.path.exists(path):
            return None
        
        with open(path, "r") as f:
            config = json.load(f)
            return config
        
    def load_analysis(self, path_dir):
        with open(f"{path_dir}/config.json", "r") as f:
            config = json.load(f)
        
        project_info = config['project_info']
        print("project_info:", project_info)
        
        images_data = config['image_metatada']
        print("Cargando datos.....")
        images_data = {i: images_data[str(i)] for i in range(len(images_data))}
        field_information = config["field_information"]
        identifier_id = None if "identifier_id" not in project_info else project_info["identifier_id"]
        analysis_data = AnalysisData(base_dir = project_info['base_dir'],
                                     identifier_id = identifier_id,
                                    name = project_info['name'], 
                                    images_data=images_data,
                                    alt_avg = project_info['alt_avg'],
                                    gsd_avg = project_info['gsd_avg'],
                                    adquisition_date = project_info['adquisition_date']
                                    )
        
        

        
        analysis_data.update_field_info(stage=field_information["stage"],
                                        soil_type=field_information["soil_type"],
                                        irrigation_type = field_information["irrigation_type"])
        
        
        local_process_config = self.load_local_process_config(path_dir)
        print("local_process_config:", local_process_config)
        
        if local_process_config is None:
            local_process_config = self.appdata_manager.load_process_config()
        
        print("local_process_config:", local_process_config)
 
        if local_process_config:
            target_resolution_option = local_process_config["target_resolution_option"]
            tresh_stages = local_process_config["tresh_stages"]
            analysis_data.set_target_resolution(target_resolution_option)
            analysis_data.set_thresh_stages(tresh_stages)


        print("Actualizando Vistas.....")
        
        self.main_window.update_analysis_data(analysis_data)

        result_dir = self.main_window.analysis_data_store.base_dir

        print("Cargando result_dir:", result_dir)

        mosaic_path = f"{result_dir}/mosaic/rgb/tiles"
        
        if os.path.exists(mosaic_path):
            self.main_window.page_map_trees.layers_ready.emit(result_dir)
            self.main_window.enable_nav_item(2)
            self.main_window.switch_page(2, True)
            
        else:
            self.main_window.enable_nav_item(1)
            self.main_window.switch_page(1, True)

    def open_analysis(self):
        path_dir = QFileDialog.getExistingDirectory(
            self,
            "Seleciona Carpeta de Analisis Anterior",
            "",
        )

        if path_dir:
            print("Ruta de analisis:", path_dir)
            self.load_analysis(path_dir)


