#include <QApplication>
#include <QQmlApplicationEngine>
#include <QSystemTrayIcon>
#include <QMenu>
#include <QQuickWindow>
#include <QCloseEvent>
#include <QIcon>
#include <QPixmap>
#include <QPainter>
#include <QDir>
#include "keyfreq_icon_data.h"
#include "keycounter.h"

static QIcon loadAppIcon()
{
    QPixmap pix;
    if (pix.loadFromData(kKeyfreqIconPng, kKeyfreqIconPngLen, "PNG"))
        return QIcon(pix);

    QStringList paths = {
        ":/keyfreq_icon.png",
        QCoreApplication::applicationDirPath() + "/keyfreq_icon.png",
        QDir::currentPath() + "/keyfreq_icon.png",
    };
    for (const auto &p : paths) {
        QIcon icon(p);
        if (!icon.isNull())
            return icon;
    }
    if (!QIcon::fromTheme("input-keyboard").isNull())
        return QIcon::fromTheme("input-keyboard");

    QIcon icon;
    for (int size : {16, 32, 64}) {
        QPixmap pix(size, size);
        pix.fill(Qt::transparent);
        QPainter painter(&pix);
        painter.setRenderHint(QPainter::Antialiasing);
        painter.setBrush(QColor("#e67e22"));
        painter.setPen(Qt::NoPen);
        int r = qMax(size / 8, 2);
        painter.drawRoundedRect(1, 1, size - 2, size - 2, r, r);
        painter.setPen(QColor("#000000"));
        QFont f = painter.font();
        f.setPixelSize(size * 0.45);
        f.setBold(true);
        painter.setFont(f);
        painter.drawText(pix.rect(), Qt::AlignCenter, "K");
        painter.end();
        icon.addPixmap(pix);
    }
    return icon;
}

class TrayFilter : public QObject
{
public:
    QSystemTrayIcon *tray = nullptr;
    QQuickWindow *window = nullptr;

    TrayFilter(QObject *parent = nullptr) : QObject(parent) {}

    bool eventFilter(QObject *obj, QEvent *event) override
    {
        if (obj == window && event->type() == QEvent::Close) {
            if (KeyCounter::instance())
                KeyCounter::instance()->saveData();
            window->setVisible(false);
            event->ignore();
            return true;
        }
        return QObject::eventFilter(obj, event);
    }
};

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);
    app.setQuitOnLastWindowClosed(false);
    app.setWindowIcon(loadAppIcon());
    app.setApplicationName("KeyStats");

    QQmlApplicationEngine engine;
    QObject::connect(
        &engine,
        &QQmlApplicationEngine::objectCreationFailed,
        &app,
        []() { QCoreApplication::exit(-1); },
        Qt::QueuedConnection);

    QObject::connect(&engine, &QQmlApplicationEngine::objectCreated,
        [&app](QObject *object, const QUrl &) {
            QQuickWindow *window = qobject_cast<QQuickWindow *>(object);
            if (!window)
                return;

            window->setIcon(app.windowIcon());

            QSystemTrayIcon *tray = new QSystemTrayIcon(&app);
            tray->setIcon(app.windowIcon());
            tray->setToolTip("Keyboard & Mouse Counter");

            QMenu *menu = new QMenu();
            QAction *showAction = menu->addAction("Show");
            QAction *quitAction = menu->addAction("Quit");
            tray->setContextMenu(menu);

            QObject::connect(showAction, &QAction::triggered, window, [window]() {
                window->show();
                window->raise();
                window->requestActivate();
            });
            QObject::connect(quitAction, &QAction::triggered, &app, &QApplication::quit);
            QObject::connect(tray, &QSystemTrayIcon::activated,
                [window](QSystemTrayIcon::ActivationReason reason) {
                    if (reason == QSystemTrayIcon::DoubleClick) {
                        window->show();
                        window->raise();
                        window->requestActivate();
                    }
                });

            TrayFilter *filter = new TrayFilter(window);
            filter->tray = tray;
            filter->window = window;
            window->installEventFilter(filter);

            tray->show();
        });

    QObject::connect(&app, &QApplication::aboutToQuit, []() {
        if (KeyCounter::instance())
            KeyCounter::instance()->saveData();
    });

    engine.loadFromModule("keystats", "Main");

    return app.exec();
}
