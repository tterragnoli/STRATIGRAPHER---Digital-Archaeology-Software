"""Main PySide6 window for STRATIGRAPHER."""

from __future__ import annotations

from pathlib import Path

from pydantic import ValidationError
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QCloseEvent, QPixmap, QResizeEvent
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from stratigrapher.database import (
    FindRepository,
    StratigraphicUnitRepository,
    create_db_engine,
    create_session_factory,
    init_db,
)
from stratigrapher.database.models import (
    FindDB,
    StratigraphicRelationshipDB,
    StratigraphicUnitDB,
)
from stratigrapher.models import (
    Find,
    FindCategory,
    RelationshipType,
    StratigraphicRelationship,
    StratigraphicType,
    StratigraphicUnit,
)
from stratigrapher.stratigraphy import HarrisMatrix, StratigraphicGraph


class MainWindow(QMainWindow):
    """Display stratigraphic units, finds, and a Harris Matrix."""

    def __init__(self, db_path: Path) -> None:
        """Initialize the window and connect it to the database."""
        super().__init__()
        self._db_path = db_path
        self._engine = create_db_engine(db_path)
        init_db(self._engine)
        self._session_factory = create_session_factory(self._engine)
        self._matrix_pixmap: QPixmap | None = None

        self.setWindowTitle("STRATIGRAPHER")
        self.resize(1000, 700)
        self._create_menu()
        self._create_tabs()
        self.refresh_units()
        self.refresh_finds()

    def _create_menu(self) -> None:
        """Create File and Help menus."""
        file_menu = self.menuBar().addMenu("&File")
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        help_menu = self.menuBar().addMenu("&Help")
        about_action = QAction("About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _create_tabs(self) -> None:
        """Create and install the three main application tabs."""
        tabs = QTabWidget()
        tabs.addTab(self._build_units_tab(), "Stratigraphic Units")
        tabs.addTab(self._build_finds_tab(), "Finds")
        tabs.addTab(self._build_harris_tab(), "Harris Matrix")
        self.setCentralWidget(tabs)

    @staticmethod
    def _configure_table(table: QTableWidget, headers: list[str]) -> None:
        """Configure a non-editable table with row selection."""
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.horizontalHeader().setStretchLastSection(True)

    def _build_units_tab(self) -> QWidget:
        """Build the stratigraphic unit table and action buttons."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        self._unit_table = QTableWidget()
        self._configure_table(
            self._unit_table,
            ["US", "Project", "Site", "Type", "Description"],
        )
        layout.addWidget(self._unit_table)

        buttons = QHBoxLayout()
        refresh_button = QPushButton("Refresh")
        add_button = QPushButton("Add")
        delete_button = QPushButton("Delete")
        refresh_button.clicked.connect(self.refresh_units)
        add_button.clicked.connect(self.add_unit)
        delete_button.clicked.connect(self.delete_unit)
        buttons.addWidget(refresh_button)
        buttons.addWidget(add_button)
        buttons.addWidget(delete_button)
        layout.addLayout(buttons)
        return tab

    def _build_finds_tab(self) -> QWidget:
        """Build the finds table and action buttons."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        self._find_table = QTableWidget()
        self._configure_table(
            self._find_table,
            ["Find", "US", "Material", "Category", "Description"],
        )
        layout.addWidget(self._find_table)

        buttons = QHBoxLayout()
        refresh_button = QPushButton("Refresh")
        add_button = QPushButton("Add")
        delete_button = QPushButton("Delete")
        refresh_button.clicked.connect(self.refresh_finds)
        add_button.clicked.connect(self.add_find)
        delete_button.clicked.connect(self.delete_find)
        buttons.addWidget(refresh_button)
        buttons.addWidget(add_button)
        buttons.addWidget(delete_button)
        layout.addLayout(buttons)
        return tab

    def _build_harris_tab(self) -> QWidget:
        """Build the Harris Matrix generation and image display controls."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        description = QLabel(
            "Generate a Harris Matrix from the recorded stratigraphic data."
        )
        generate_button = QPushButton("Generate Harris Matrix")
        generate_button.clicked.connect(self.generate_harris_matrix)
        self._matrix_label = QLabel("No Harris Matrix generated.")
        self._matrix_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._matrix_label.setMinimumSize(500, 400)
        self._matrix_label.setWordWrap(True)
        layout.addWidget(description)
        layout.addWidget(generate_button)
        layout.addWidget(self._matrix_label, stretch=1)
        return tab

    def refresh_units(self) -> None:
        """Reload all stratigraphic units into the table."""
        try:
            with self._session_factory() as session:
                statement = select(StratigraphicUnitDB).order_by(
                    StratigraphicUnitDB.project_id,
                    StratigraphicUnitDB.us_number,
                )
                units = list(session.scalars(statement).all())
        except SQLAlchemyError as error:
            QMessageBox.critical(self, "Database Error", str(error))
            return

        self._unit_table.setRowCount(len(units))
        for row, unit in enumerate(units):
            values = (
                unit.us_number,
                unit.project_id,
                unit.site,
                unit.stratigraphic_type,
                unit.description,
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column == 0:
                    item.setData(Qt.ItemDataRole.UserRole, unit.id)
                self._unit_table.setItem(row, column, item)

    def refresh_finds(self) -> None:
        """Reload all finds into the table."""
        try:
            with self._session_factory() as session:
                statement = select(FindDB).order_by(
                    FindDB.project_id,
                    FindDB.find_number,
                )
                finds = list(session.scalars(statement).all())
        except SQLAlchemyError as error:
            QMessageBox.critical(self, "Database Error", str(error))
            return

        self._find_table.setRowCount(len(finds))
        for row, find in enumerate(finds):
            values = (
                find.find_number,
                find.us_number,
                find.material,
                find.category,
                find.description,
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column == 0:
                    item.setData(Qt.ItemDataRole.UserRole, find.id)
                self._find_table.setItem(row, column, item)

    @staticmethod
    def _add_form_buttons(
        dialog: QDialog,
        layout: QFormLayout,
    ) -> None:
        """Add standard OK and Cancel buttons to a form dialog."""
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)

    def add_unit(self) -> None:
        """Prompt for required unit fields and save the new unit."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Stratigraphic Unit")
        form = QFormLayout(dialog)
        us_number = QLineEdit()
        project_id = QLineEdit()
        site = QLineEdit()
        description = QLineEdit()
        unit_type = QComboBox()
        unit_type.addItems([value.value for value in StratigraphicType])
        form.addRow("US number", us_number)
        form.addRow("Project", project_id)
        form.addRow("Site", site)
        form.addRow("Type", unit_type)
        form.addRow("Description", description)
        self._add_form_buttons(dialog, form)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        try:
            unit = StratigraphicUnit(
                us_number=us_number.text(),
                project_id=project_id.text(),
                site=site.text(),
                description=description.text(),
                stratigraphic_type=unit_type.currentText(),
            )
            with self._session_factory() as session:
                StratigraphicUnitRepository(session).add(unit)
        except ValidationError as error:
            QMessageBox.warning(self, "Invalid Unit", str(error))
            return
        except SQLAlchemyError as error:
            QMessageBox.critical(self, "Database Error", str(error))
            return
        self.refresh_units()

    def add_find(self) -> None:
        """Prompt for required find fields and save the new find."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Find")
        form = QFormLayout(dialog)
        find_number = QLineEdit()
        us_number = QLineEdit()
        project_id = QLineEdit()
        material = QLineEdit()
        category = QComboBox()
        category.addItems([value.value for value in FindCategory])
        description = QLineEdit()
        form.addRow("Find number", find_number)
        form.addRow("US number", us_number)
        form.addRow("Project", project_id)
        form.addRow("Material", material)
        form.addRow("Category", category)
        form.addRow("Description", description)
        self._add_form_buttons(dialog, form)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        try:
            find = Find(
                find_number=find_number.text(),
                us_number=us_number.text(),
                project_id=project_id.text(),
                material=material.text(),
                category=category.currentText(),
                description=description.text(),
            )
            with self._session_factory() as session:
                FindRepository(session).add(find)
        except ValidationError as error:
            QMessageBox.warning(self, "Invalid Find", str(error))
            return
        except SQLAlchemyError as error:
            QMessageBox.critical(self, "Database Error", str(error))
            return
        self.refresh_finds()

    @staticmethod
    def _selected_record_id(table: QTableWidget, record_type: str) -> int | None:
        """Return the selected row's database ID, or show a selection warning."""
        row = table.currentRow()
        if row < 0:
            QMessageBox.information(
                table,
                "No Selection",
                f"Select a {record_type} to delete.",
            )
            return None
        item = table.item(row, 0)
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def delete_unit(self) -> None:
        """Delete the selected stratigraphic unit."""
        record_id = self._selected_record_id(self._unit_table, "unit")
        if record_id is None:
            return
        answer = QMessageBox.question(
            self,
            "Delete Unit",
            "Delete the selected stratigraphic unit?",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            with self._session_factory() as session:
                unit = session.get(StratigraphicUnitDB, record_id)
                if unit is not None:
                    session.delete(unit)
                    session.commit()
        except SQLAlchemyError as error:
            QMessageBox.critical(self, "Database Error", str(error))
            return
        self.refresh_units()

    def delete_find(self) -> None:
        """Delete the selected archaeological find."""
        record_id = self._selected_record_id(self._find_table, "find")
        if record_id is None:
            return
        answer = QMessageBox.question(
            self,
            "Delete Find",
            "Delete the selected find?",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            with self._session_factory() as session:
                find = session.get(FindDB, record_id)
                if find is not None:
                    session.delete(find)
                    session.commit()
        except SQLAlchemyError as error:
            QMessageBox.critical(self, "Database Error", str(error))
            return
        self.refresh_finds()

    def generate_harris_matrix(self) -> None:
        """Generate the matrix image from all stored units and relationships."""
        try:
            with self._session_factory() as session:
                units = list(
                    session.scalars(select(StratigraphicUnitDB)).all()
                )
                relationships = list(
                    session.scalars(select(StratigraphicRelationshipDB)).all()
                )
        except SQLAlchemyError as error:
            QMessageBox.critical(self, "Database Error", str(error))
            return

        if not units:
            QMessageBox.information(
                self,
                "No Stratigraphic Units",
                "Add stratigraphic units before generating a Harris Matrix.",
            )
            return

        graph = StratigraphicGraph()
        for unit in units:
            graph.add_unit(unit.us_number)
        try:
            for relationship in relationships:
                graph.add_relationship(
                    StratigraphicRelationship(
                        from_us=relationship.from_us,
                        to_us=relationship.to_us,
                        relationship_type=RelationshipType(
                            relationship.relationship_type
                        ),
                        notes=relationship.notes,
                    )
                )
        except (ValueError, ValidationError) as error:
            QMessageBox.critical(
                self,
                "Invalid Relationship",
                str(error),
            )
            return

        output_path = self._db_path.parent / "harris_matrix.png"
        try:
            HarrisMatrix(graph).draw(output_path)
        except (OSError, ValueError) as error:
            QMessageBox.critical(self, "Matrix Error", str(error))
            return

        self._matrix_pixmap = QPixmap(str(output_path))
        self._update_matrix_image()
        self._matrix_label.setToolTip(str(output_path))

    def _update_matrix_image(self) -> None:
        """Scale the generated matrix image to fit its display label."""
        if self._matrix_pixmap is None:
            return
        self._matrix_label.setPixmap(
            self._matrix_pixmap.scaled(
                self._matrix_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

    def resizeEvent(self, event: QResizeEvent) -> None:
        """Rescale the matrix image when the main window is resized."""
        super().resizeEvent(event)
        self._update_matrix_image()

    def _show_about(self) -> None:
        """Display application information."""
        QMessageBox.about(
            self,
            "About STRATIGRAPHER",
            "STRATIGRAPHER\nArchaeological stratigraphy and context management.",
        )

    def closeEvent(self, event: QCloseEvent) -> None:
        """Dispose of database resources when the window closes."""
        self._engine.dispose()
        super().closeEvent(event)
