from PySide6.QtCore import QCoreApplication, QMetaObject, QRect, QSize, Qt
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenuBar,
    QPushButton,
    QSizePolicy,
    QSpacerItem,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)


class Ui_MainWindow:
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1440, 900)
        MainWindow.setMinimumSize(QSize(1100, 720))
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        self.rootLayout = QHBoxLayout(self.centralwidget)
        self.rootLayout.setSpacing(0)
        self.rootLayout.setObjectName("rootLayout")
        self.rootLayout.setContentsMargins(0, 0, 0, 0)
        self.sidebar = QFrame(self.centralwidget)
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setMinimumSize(QSize(240, 0))
        self.sidebar.setMaximumSize(QSize(240, 16777215))
        self.sidebar.setFrameShape(QFrame.NoFrame)
        self.sidebarLayout = QVBoxLayout(self.sidebar)
        self.sidebarLayout.setSpacing(8)
        self.sidebarLayout.setObjectName("sidebarLayout")
        self.sidebarLayout.setContentsMargins(20, 24, 20, 20)
        self.brandLayout = QHBoxLayout()
        self.brandLayout.setSpacing(10)
        self.brandLayout.setObjectName("brandLayout")
        self.brandMark = QLabel(self.sidebar)
        self.brandMark.setObjectName("brandMark")
        self.brandMark.setAlignment(Qt.AlignCenter)

        self.brandLayout.addWidget(self.brandMark)

        self.brandName = QLabel(self.sidebar)
        self.brandName.setObjectName("brandName")

        self.brandLayout.addWidget(self.brandName)

        self.brandSpacer = QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.brandLayout.addItem(self.brandSpacer)


        self.sidebarLayout.addLayout(self.brandLayout)

        self.sidebarTopSpacer = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.sidebarLayout.addItem(self.sidebarTopSpacer)

        self.navCaption = QLabel(self.sidebar)
        self.navCaption.setObjectName("navCaption")

        self.sidebarLayout.addWidget(self.navCaption)

        self.todayButton = QPushButton(self.sidebar)
        self.todayButton.setObjectName("todayButton")
        self.todayButton.setCheckable(True)
        self.todayButton.setChecked(True)
        self.todayButton.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.sidebarLayout.addWidget(self.todayButton)

        self.analyticsButton = QPushButton(self.sidebar)
        self.analyticsButton.setObjectName("analyticsButton")
        self.analyticsButton.setCheckable(True)
        self.analyticsButton.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.sidebarLayout.addWidget(self.analyticsButton)

        self.historyButton = QPushButton(self.sidebar)
        self.historyButton.setObjectName("historyButton")
        self.historyButton.setCheckable(True)
        self.historyButton.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.sidebarLayout.addWidget(self.historyButton)

        self.sidebarMiddleSpacer = QSpacerItem(20, 24, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.sidebarLayout.addItem(self.sidebarMiddleSpacer)

        self.manageCaption = QLabel(self.sidebar)
        self.manageCaption.setObjectName("manageCaption")

        self.sidebarLayout.addWidget(self.manageCaption)

        self.settingsButton = QPushButton(self.sidebar)
        self.settingsButton.setObjectName("settingsButton")
        self.settingsButton.setCheckable(True)
        self.settingsButton.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.sidebarLayout.addWidget(self.settingsButton)

        self.sidebarBottomSpacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.sidebarLayout.addItem(self.sidebarBottomSpacer)


        self.rootLayout.addWidget(self.sidebar)

        self.mainContent = QWidget(self.centralwidget)
        self.mainContent.setObjectName("mainContent")
        self.mainLayout = QVBoxLayout(self.mainContent)
        self.mainLayout.setSpacing(20)
        self.mainLayout.setObjectName("mainLayout")
        self.mainLayout.setContentsMargins(32, 24, 32, 28)
        self.headerLayout = QHBoxLayout()
        self.headerLayout.setSpacing(16)
        self.headerLayout.setObjectName("headerLayout")
        self.headerTitleLayout = QVBoxLayout()
        self.headerTitleLayout.setSpacing(4)
        self.headerTitleLayout.setObjectName("headerTitleLayout")
        self.pageTitle = QLabel(self.mainContent)
        self.pageTitle.setObjectName("pageTitle")

        self.headerTitleLayout.addWidget(self.pageTitle)

        self.dateLabel = QLabel(self.mainContent)
        self.dateLabel.setObjectName("dateLabel")

        self.headerTitleLayout.addWidget(self.dateLabel)


        self.headerLayout.addLayout(self.headerTitleLayout)

        self.headerSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.headerLayout.addItem(self.headerSpacer)

        self.addEntryButton = QPushButton(self.mainContent)
        self.addEntryButton.setObjectName("addEntryButton")
        self.addEntryButton.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.headerLayout.addWidget(self.addEntryButton)


        self.mainLayout.addLayout(self.headerLayout)

        self.summaryLayout = QHBoxLayout()
        self.summaryLayout.setSpacing(16)
        self.summaryLayout.setObjectName("summaryLayout")
        self.trackedCard = QFrame(self.mainContent)
        self.trackedCard.setObjectName("trackedCard")
        self.trackedCard.setFrameShape(QFrame.StyledPanel)
        self.trackedCardLayout = QVBoxLayout(self.trackedCard)
        self.trackedCardLayout.setSpacing(8)
        self.trackedCardLayout.setObjectName("trackedCardLayout")
        self.trackedCardLayout.setContentsMargins(20, 18, 20, 18)
        self.trackedCaption = QLabel(self.trackedCard)
        self.trackedCaption.setObjectName("trackedCaption")

        self.trackedCardLayout.addWidget(self.trackedCaption)

        self.trackedValue = QLabel(self.trackedCard)
        self.trackedValue.setObjectName("trackedValue")

        self.trackedCardLayout.addWidget(self.trackedValue)

        self.trackedHint = QLabel(self.trackedCard)
        self.trackedHint.setObjectName("trackedHint")

        self.trackedCardLayout.addWidget(self.trackedHint)


        self.summaryLayout.addWidget(self.trackedCard)

        self.activitiesCard = QFrame(self.mainContent)
        self.activitiesCard.setObjectName("activitiesCard")
        self.activitiesCard.setFrameShape(QFrame.StyledPanel)
        self.activitiesCardLayout = QVBoxLayout(self.activitiesCard)
        self.activitiesCardLayout.setSpacing(8)
        self.activitiesCardLayout.setObjectName("activitiesCardLayout")
        self.activitiesCardLayout.setContentsMargins(20, 18, 20, 18)
        self.activitiesCaption = QLabel(self.activitiesCard)
        self.activitiesCaption.setObjectName("activitiesCaption")

        self.activitiesCardLayout.addWidget(self.activitiesCaption)

        self.activitiesValue = QLabel(self.activitiesCard)
        self.activitiesValue.setObjectName("activitiesValue")

        self.activitiesCardLayout.addWidget(self.activitiesValue)

        self.activitiesHint = QLabel(self.activitiesCard)
        self.activitiesHint.setObjectName("activitiesHint")

        self.activitiesCardLayout.addWidget(self.activitiesHint)


        self.summaryLayout.addWidget(self.activitiesCard)

        self.topCategoryCard = QFrame(self.mainContent)
        self.topCategoryCard.setObjectName("topCategoryCard")
        self.topCategoryCard.setFrameShape(QFrame.StyledPanel)
        self.topCategoryCardLayout = QVBoxLayout(self.topCategoryCard)
        self.topCategoryCardLayout.setSpacing(8)
        self.topCategoryCardLayout.setObjectName("topCategoryCardLayout")
        self.topCategoryCardLayout.setContentsMargins(20, 18, 20, 18)
        self.topCategoryCaption = QLabel(self.topCategoryCard)
        self.topCategoryCaption.setObjectName("topCategoryCaption")

        self.topCategoryCardLayout.addWidget(self.topCategoryCaption)

        self.topCategoryValue = QLabel(self.topCategoryCard)
        self.topCategoryValue.setObjectName("topCategoryValue")

        self.topCategoryCardLayout.addWidget(self.topCategoryValue)

        self.topCategoryHint = QLabel(self.topCategoryCard)
        self.topCategoryHint.setObjectName("topCategoryHint")

        self.topCategoryCardLayout.addWidget(self.topCategoryHint)


        self.summaryLayout.addWidget(self.topCategoryCard)


        self.mainLayout.addLayout(self.summaryLayout)

        self.bodyLayout = QHBoxLayout()
        self.bodyLayout.setSpacing(16)
        self.bodyLayout.setObjectName("bodyLayout")
        self.timelineCard = QFrame(self.mainContent)
        self.timelineCard.setObjectName("timelineCard")
        self.timelineCard.setFrameShape(QFrame.StyledPanel)
        self.timelineCardLayout = QVBoxLayout(self.timelineCard)
        self.timelineCardLayout.setSpacing(14)
        self.timelineCardLayout.setObjectName("timelineCardLayout")
        self.timelineCardLayout.setContentsMargins(20, 18, 20, 18)
        self.timelineHeaderLayout = QHBoxLayout()
        self.timelineHeaderLayout.setSpacing(12)
        self.timelineHeaderLayout.setObjectName("timelineHeaderLayout")
        self.timelineTitle = QLabel(self.timelineCard)
        self.timelineTitle.setObjectName("timelineTitle")

        self.timelineHeaderLayout.addWidget(self.timelineTitle)

        self.filterSpacer = QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.timelineHeaderLayout.addItem(self.filterSpacer)

        self.categoryFilter = QComboBox(self.timelineCard)
        self.categoryFilter.addItem("")
        self.categoryFilter.setObjectName("categoryFilter")
        self.categoryFilter.setMinimumSize(QSize(180, 38))

        self.timelineHeaderLayout.addWidget(self.categoryFilter)


        self.timelineCardLayout.addLayout(self.timelineHeaderLayout)

        self.timelinePlaceholder = QFrame(self.timelineCard)
        self.timelinePlaceholder.setObjectName("timelinePlaceholder")
        self.timelinePlaceholder.setMinimumSize(QSize(0, 420))
        self.timelinePlaceholder.setFrameShape(QFrame.StyledPanel)
        self.timelinePlaceholderLayout = QVBoxLayout(self.timelinePlaceholder)
        self.timelinePlaceholderLayout.setSpacing(0)
        self.timelinePlaceholderLayout.setObjectName("timelinePlaceholderLayout")
        self.timelineHint = QLabel(self.timelinePlaceholder)
        self.timelineHint.setObjectName("timelineHint")
        self.timelineHint.setAlignment(Qt.AlignCenter)

        self.timelinePlaceholderLayout.addWidget(self.timelineHint)

        self.timelineHint2 = QLabel(self.timelinePlaceholder)
        self.timelineHint2.setObjectName("timelineHint2")
        self.timelineHint2.setAlignment(Qt.AlignCenter)

        self.timelinePlaceholderLayout.addWidget(self.timelineHint2)


        self.timelineCardLayout.addWidget(self.timelinePlaceholder)


        self.bodyLayout.addWidget(self.timelineCard)

        self.rightColumn = QWidget(self.mainContent)
        self.rightColumn.setObjectName("rightColumn")
        self.rightColumn.setMinimumSize(QSize(300, 0))
        self.rightColumn.setMaximumSize(QSize(340, 16777215))
        self.rightColumnLayout = QVBoxLayout(self.rightColumn)
        self.rightColumnLayout.setSpacing(16)
        self.rightColumnLayout.setObjectName("rightColumnLayout")
        self.rightColumnLayout.setContentsMargins(0, 0, 0, 0)
        self.timerCard = QFrame(self.rightColumn)
        self.timerCard.setObjectName("timerCard")
        self.timerCard.setFrameShape(QFrame.StyledPanel)
        self.timerCardLayout = QVBoxLayout(self.timerCard)
        self.timerCardLayout.setSpacing(16)
        self.timerCardLayout.setObjectName("timerCardLayout")
        self.timerCardLayout.setContentsMargins(20, 20, 20, 20)
        self.timerTitle = QLabel(self.timerCard)
        self.timerTitle.setObjectName("timerTitle")

        self.timerCardLayout.addWidget(self.timerTitle)

        self.timerActivityName = QLabel(self.timerCard)
        self.timerActivityName.setObjectName("timerActivityName")
        self.timerActivityName.setWordWrap(True)

        self.timerCardLayout.addWidget(self.timerActivityName)

        self.timerCategory = QLabel(self.timerCard)
        self.timerCategory.setObjectName("timerCategory")

        self.timerCardLayout.addWidget(self.timerCategory)

        self.timerValue = QLabel(self.timerCard)
        self.timerValue.setObjectName("timerValue")
        self.timerValue.setAlignment(Qt.AlignCenter)

        self.timerCardLayout.addWidget(self.timerValue)

        self.timerButtonsLayout = QHBoxLayout()
        self.timerButtonsLayout.setSpacing(10)
        self.timerButtonsLayout.setObjectName("timerButtonsLayout")
        self.stopTimerButton = QPushButton(self.timerCard)
        self.stopTimerButton.setObjectName("stopTimerButton")
        self.stopTimerButton.setEnabled(False)
        self.stopTimerButton.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.timerButtonsLayout.addWidget(self.stopTimerButton)

        self.switchTimerButton = QPushButton(self.timerCard)
        self.switchTimerButton.setObjectName("switchTimerButton")
        self.switchTimerButton.setEnabled(False)
        self.switchTimerButton.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.timerButtonsLayout.addWidget(self.switchTimerButton)


        self.timerCardLayout.addLayout(self.timerButtonsLayout)


        self.rightColumnLayout.addWidget(self.timerCard)

        self.categoriesCard = QFrame(self.rightColumn)
        self.categoriesCard.setObjectName("categoriesCard")
        self.categoriesCard.setFrameShape(QFrame.StyledPanel)
        self.categoriesCardLayout = QVBoxLayout(self.categoriesCard)
        self.categoriesCardLayout.setSpacing(14)
        self.categoriesCardLayout.setObjectName("categoriesCardLayout")
        self.categoriesCardLayout.setContentsMargins(20, 20, 20, 20)
        self.categoriesTitle = QLabel(self.categoriesCard)
        self.categoriesTitle.setObjectName("categoriesTitle")

        self.categoriesCardLayout.addWidget(self.categoriesTitle)

        self.categoriesContent = QWidget(self.categoriesCard)
        self.categoriesContent.setObjectName("categoriesContent")
        self.categoriesContentLayout = QVBoxLayout(self.categoriesContent)
        self.categoriesContentLayout.setSpacing(10)
        self.categoriesContentLayout.setObjectName("categoriesContentLayout")
        self.categoriesContentLayout.setContentsMargins(0, 4, 0, 0)

        self.categoriesCardLayout.addWidget(self.categoriesContent)


        self.rightColumnLayout.addWidget(self.categoriesCard)

        self.rightSpacer = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.rightColumnLayout.addItem(self.rightSpacer)


        self.bodyLayout.addWidget(self.rightColumn)


        self.mainLayout.addLayout(self.bodyLayout)


        self.rootLayout.addWidget(self.mainContent)

        MainWindow.setCentralWidget(self.centralwidget)
        self.menuBar = QMenuBar(MainWindow)
        self.menuBar.setObjectName("menuBar")
        self.menuBar.setGeometry(QRect(0, 0, 1440, 24))
        MainWindow.setMenuBar(self.menuBar)
        self.statusBar = QStatusBar(MainWindow)
        self.statusBar.setObjectName("statusBar")
        MainWindow.setStatusBar(self.statusBar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)


    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", "TimeFlow", None))
        self.brandMark.setText(QCoreApplication.translate("MainWindow", "\u25f7", None))
        self.brandName.setText(QCoreApplication.translate("MainWindow", "TimeFlow", None))
        self.navCaption.setText(QCoreApplication.translate("MainWindow", "\u041d\u0410\u0412\u0418\u0413\u0410\u0426\u0418\u042f", None))
        self.todayButton.setText(QCoreApplication.translate("MainWindow", "  \u0421\u0435\u0433\u043e\u0434\u043d\u044f", None))
        self.analyticsButton.setText(QCoreApplication.translate("MainWindow", "  \u0410\u043d\u0430\u043b\u0438\u0442\u0438\u043a\u0430", None))
        self.historyButton.setText(QCoreApplication.translate("MainWindow", "  \u0418\u0441\u0442\u043e\u0440\u0438\u044f", None))
        self.manageCaption.setText(QCoreApplication.translate("MainWindow", "\u041f\u0420\u0418\u041b\u041e\u0416\u0415\u041d\u0418\u0415", None))
        self.settingsButton.setText(QCoreApplication.translate("MainWindow", "  \u041a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438", None))
        self.mainContent.setObjectName(QCoreApplication.translate("MainWindow", "mainContent", None))
        self.pageTitle.setText(QCoreApplication.translate("MainWindow", "\u0421\u0435\u0433\u043e\u0434\u043d\u044f", None))
        self.dateLabel.setText(QCoreApplication.translate("MainWindow", "\u0421\u0440\u0435\u0434\u0430, 19 \u043d\u043e\u044f\u0431\u0440\u044f 2026", None))
        self.addEntryButton.setText(QCoreApplication.translate("MainWindow", "+  \u0414\u043e\u0431\u0430\u0432\u0438\u0442\u044c \u0437\u0430\u043f\u0438\u0441\u044c", None))
        self.trackedCaption.setText(QCoreApplication.translate("MainWindow", "\u0417\u0410\u041f\u0418\u0421\u0410\u041d\u041e \u0421\u0415\u0413\u041e\u0414\u041d\u042f", None))
        self.trackedValue.setText(QCoreApplication.translate("MainWindow", "0 \u043c\u0438\u043d", None))
        self.trackedHint.setText(QCoreApplication.translate("MainWindow", "\u0423\u0447\u0442\u0451\u043d\u043d\u043e\u0435 \u0432\u0440\u0435\u043c\u044f", None))
        self.activitiesCaption.setText(QCoreApplication.translate("MainWindow", "\u0410\u041a\u0422\u0418\u0412\u041d\u041e\u0421\u0422\u0415\u0419", None))
        self.activitiesValue.setText(QCoreApplication.translate("MainWindow", "0", None))
        self.activitiesHint.setText(QCoreApplication.translate("MainWindow", "\u0417\u0430 \u0442\u0435\u043a\u0443\u0449\u0438\u0439 \u0434\u0435\u043d\u044c", None))
        self.topCategoryCaption.setText(QCoreApplication.translate("MainWindow", "\u041e\u0421\u041d\u041e\u0412\u041d\u0410\u042f \u041a\u0410\u0422\u0415\u0413\u041e\u0420\u0418\u042f", None))
        self.topCategoryValue.setText(QCoreApplication.translate("MainWindow", "\u2014", None))
        self.topCategoryHint.setText(QCoreApplication.translate("MainWindow", "\u041f\u043e\u043a\u0430 \u043d\u0435\u0442 \u0434\u0430\u043d\u043d\u044b\u0445", None))
        self.timelineTitle.setText(QCoreApplication.translate("MainWindow", "\u0425\u0440\u043e\u043d\u043e\u043b\u043e\u0433\u0438\u044f \u0434\u043d\u044f", None))
        self.categoryFilter.setItemText(0, QCoreApplication.translate("MainWindow", "\u0412\u0441\u0435 \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438", None))

        self.timelineHint.setText(QCoreApplication.translate("MainWindow", "\u0412\u0440\u0435\u043c\u0435\u043d\u043d\u0430\u044f \u0448\u043a\u0430\u043b\u0430 00:00\u201324:00", None))
        self.timelineHint2.setText(QCoreApplication.translate("MainWindow", "\u0417\u0430\u043f\u0443\u0441\u0442\u0438\u0442\u0435 \u0442\u0430\u0439\u043c\u0435\u0440 \u0438\u043b\u0438 \u0434\u043e\u0431\u0430\u0432\u044c\u0442\u0435 \u0437\u0430\u043f\u0438\u0441\u044c", None))
        self.timerTitle.setText(QCoreApplication.translate("MainWindow", "\u0422\u0435\u043a\u0443\u0449\u0430\u044f \u0430\u043a\u0442\u0438\u0432\u043d\u043e\u0441\u0442\u044c", None))
        self.timerActivityName.setText(QCoreApplication.translate("MainWindow", "\u041d\u0435\u0442 \u0430\u043a\u0442\u0438\u0432\u043d\u043e\u0439 \u0430\u043a\u0442\u0438\u0432\u043d\u043e\u0441\u0442\u0438", None))
        self.timerCategory.setText("")
        self.timerValue.setText(QCoreApplication.translate("MainWindow", "00:00:00", None))
        self.stopTimerButton.setText(QCoreApplication.translate("MainWindow", "\u0417\u0430\u0432\u0435\u0440\u0448\u0438\u0442\u044c", None))
        self.switchTimerButton.setText(QCoreApplication.translate("MainWindow", "\u0421\u043c\u0435\u043d\u0438\u0442\u044c", None))
        self.categoriesTitle.setText(QCoreApplication.translate("MainWindow", "\u0412\u0440\u0435\u043c\u044f \u043f\u043e \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u044f\u043c", None))
        self.statusBar.setObjectName(QCoreApplication.translate("MainWindow", "statusBar", None))


