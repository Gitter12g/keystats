#include "keycounter.h"
#include "xlsxmanager.h"
#include <QMessageBox>
#include <QApplication>
#include <QWindow>
#include <algorithm>

#ifdef Q_OS_WIN
#include <QSettings>
#include <QDir>
#endif

KeyCounter *KeyCounter::s_instance = nullptr;

KeyCounter::KeyCounter(QObject *parent)
    : QObject(parent)
    , m_refreshTimer(new QTimer(this))
    , m_midnightTimer(new QTimer(this))
    , m_xlsx(new XlsxManager(this))
{
    s_instance = this;
    m_currentDate = QDate::currentDate();
    m_elapsed.start();
    m_pausedMs = 0;

    connect(m_refreshTimer, &QTimer::timeout, this, &KeyCounter::refreshData);
    m_refreshTimer->start(500);

    connect(m_midnightTimer, &QTimer::timeout, this, &KeyCounter::checkMidnight);
    m_midnightTimer->start(10000);

    loadData();

#ifdef Q_OS_WIN
    QSettings settings("HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Run", QSettings::NativeFormat);
    QString appName = QCoreApplication::applicationName();
    if (appName.isEmpty())
        appName = "appkeystats";
    m_autoStartup = settings.contains(appName);
#endif
}

KeyCounter::~KeyCounter()
{
    removeHooks();
    if (s_instance == this)
        s_instance = nullptr;
}

QString KeyCounter::elapsedTimeFormatted() const
{
    qint64 totalSec = m_recording
        ? static_cast<qint64>(m_elapsed.elapsed() / 1000)
        : static_cast<qint64>(m_pausedMs / 1000);

    qint64 h = totalSec / 3600;
    qint64 m = (totalSec % 3600) / 60;
    qint64 s = totalSec % 60;
    return QString("%1:%2:%3")
        .arg(h, 2, 10, QChar('0'))
        .arg(m, 2, 10, QChar('0'))
        .arg(s, 2, 10, QChar('0'));
}

double KeyCounter::mouseLeftFreq() const
{
    int total = m_leftCount + m_rightCount + m_middleCount;
    return total > 0 ? 100.0 * m_leftCount / total : 0.0;
}

double KeyCounter::mouseRightFreq() const
{
    int total = m_leftCount + m_rightCount + m_middleCount;
    return total > 0 ? 100.0 * m_rightCount / total : 0.0;
}

double KeyCounter::mouseMiddleFreq() const
{
    int total = m_leftCount + m_rightCount + m_middleCount;
    return total > 0 ? 100.0 * m_middleCount / total : 0.0;
}

void KeyCounter::startRecording()
{
    if (m_recording)
        return;

    m_recording = true;
    m_elapsed.restart();
    setupHooks();
    m_refreshTimer->start(500);
    emit recordingChanged();
}

void KeyCounter::stopRecording()
{
    if (!m_recording)
        return;

    m_recording = false;
    m_pausedMs = m_elapsed.elapsed();
    removeHooks();
    m_refreshTimer->stop();
    refreshData();
    emit recordingChanged();
}

void KeyCounter::clearData()
{
    m_keyCounts.clear();
    m_pressedKeys.clear();
    m_leftCount = 0;
    m_rightCount = 0;
    m_middleCount = 0;
    m_totalKeys = 0;
    m_pausedMs = 0;

    if (m_recording) {
        m_elapsed.restart();
    }

    refreshData();

    emit keyboardTotalChanged();
    emit mouseLeftChanged();
    emit mouseRightChanged();
    emit mouseMiddleChanged();
    emit mouseTotalChanged();
    emit elapsedChanged();
    emit mouseFreqChanged();
}

bool KeyCounter::saveData()
{
    DayStats stats = buildDayStats();
    if (m_xlsx->saveDay(stats)) {
        emit saveSuccess();
        return true;
    }
    emit saveFailed("Failed to save file");
    return false;
}

void KeyCounter::toggleAlwaysOnTop()
{
    setAlwaysOnTop(!m_alwaysOnTop);
}

void KeyCounter::toggleAutoStartup()
{
    setAutoStartup(!m_autoStartup);
}

void KeyCounter::setAlwaysOnTop(bool on)
{
    if (m_alwaysOnTop == on)
        return;
    m_alwaysOnTop = on;
    emit alwaysOnTopChanged();

#ifdef Q_OS_WIN
    QWindow *win = qApp->focusWindow();
    if (!win) {
        auto windows = qApp->topLevelWindows();
        for (auto *w : windows) {
            if (w->isVisible()) {
                win = w;
                break;
            }
        }
    }
    if (win) {
        HWND hwnd = reinterpret_cast<HWND>(win->winId());
        if (hwnd) {
            SetWindowPos(hwnd, on ? HWND_TOPMOST : HWND_NOTOPMOST, 0, 0, 0, 0,
                         SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE);
        }
    }
#endif
}

void KeyCounter::setAutoStartup(bool on)
{
    if (m_autoStartup == on)
        return;
    m_autoStartup = on;
    emit autoStartupChanged();
    applyStartupSetting();
}

void KeyCounter::applyStartupSetting()
{
#ifdef Q_OS_WIN
    QSettings settings("HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Run", QSettings::NativeFormat);
    QString appName = QCoreApplication::applicationName();
    if (appName.isEmpty())
        appName = "appkeystats";
    if (m_autoStartup) {
        QString exePath = QDir::toNativeSeparators(QCoreApplication::applicationFilePath());
        settings.setValue(appName, "\"" + exePath + "\"");
    } else {
        settings.remove(appName);
    }
    settings.sync();
#endif
}

void KeyCounter::setupHooks()
{
#ifdef Q_OS_WIN
    if (m_keyboardHook)
        return;

    HINSTANCE hInst = GetModuleHandle(nullptr);
    m_keyboardHook = SetWindowsHookEx(WH_KEYBOARD_LL, keyboardProc, hInst, 0);
    m_mouseHook = SetWindowsHookEx(WH_MOUSE_LL, mouseProc, hInst, 0);
#endif
}

void KeyCounter::removeHooks()
{
#ifdef Q_OS_WIN
    if (m_keyboardHook) {
        UnhookWindowsHookEx(m_keyboardHook);
        m_keyboardHook = nullptr;
    }
    if (m_mouseHook) {
        UnhookWindowsHookEx(m_mouseHook);
        m_mouseHook = nullptr;
    }
#endif
}

void KeyCounter::refreshData()
{
    emit elapsedChanged();
    emit mouseFreqChanged();

    QList<QPair<int, int>> entries;
    for (auto it = m_keyCounts.constBegin(); it != m_keyCounts.constEnd(); ++it) {
        entries.append({it.key(), it.value()});
    }
    std::sort(entries.begin(), entries.end(), [](const QPair<int, int> &a, const QPair<int, int> &b) {
        return a.second > b.second;
    });

    m_keyData.clear();
    m_keyData.reserve(entries.size());
    for (const auto &pair : entries) {
        QVariantMap item;
        item["name"] = keyName(pair.first);
        item["count"] = pair.second;
        item["frequency"] = m_totalKeys > 0 ? 100.0 * pair.second / m_totalKeys : 0.0;
        m_keyData.append(item);
    }

    emit keyDataChanged();
}

void KeyCounter::onKeyDown(int vkCode)
{
    if (m_pressedKeys.contains(vkCode))
        return;

    m_pressedKeys.insert(vkCode);
    m_keyCounts[vkCode]++;
    m_totalKeys++;
    emit keyboardTotalChanged();
}

void KeyCounter::onKeyUp(int vkCode)
{
    m_pressedKeys.remove(vkCode);
}

void KeyCounter::onMouseDown(int button)
{
#ifdef Q_OS_WIN
    if (button == VK_LBUTTON) {
        m_leftCount++;
        emit mouseLeftChanged();
        emit mouseTotalChanged();
    } else if (button == VK_RBUTTON) {
        m_rightCount++;
        emit mouseRightChanged();
        emit mouseTotalChanged();
    } else if (button == VK_MBUTTON) {
        m_middleCount++;
        emit mouseMiddleChanged();
        emit mouseTotalChanged();
    }
#endif
}

DayStats KeyCounter::buildDayStats() const
{
    DayStats stats;
    stats.dateTime = QDateTime::currentDateTime();
    stats.keyTotal = m_totalKeys;
    stats.keys = m_keyCounts.size();

    QList<QPair<int, int>> entries;
    for (auto it = m_keyCounts.constBegin(); it != m_keyCounts.constEnd(); ++it) {
        entries.append({it.key(), it.value()});
    }
    std::sort(entries.begin(), entries.end(), [](const QPair<int, int> &a, const QPair<int, int> &b) {
        return a.second > b.second;
    });

    for (int i = 0; i < qMin(entries.size(), 10); i++) {
        TopKeyEntry entry;
        entry.name = keyName(entries[i].first);
        entry.count = entries[i].second;
        entry.freq = m_totalKeys > 0 ? std::round(100.0 * entries[i].second / m_totalKeys * 10.0) / 10.0 : 0.0;
        stats.topKeys.append(entry);
    }

    int mouseTotal = m_leftCount + m_rightCount + m_middleCount;
    stats.mouseTotal = mouseTotal;
    stats.lCnt = m_leftCount;
    stats.lFreq = mouseTotal > 0 ? std::round(100.0 * m_leftCount / mouseTotal * 10.0) / 10.0 : 0.0;
    stats.rCnt = m_rightCount;
    stats.rFreq = mouseTotal > 0 ? std::round(100.0 * m_rightCount / mouseTotal * 10.0) / 10.0 : 0.0;
    stats.mCnt = m_middleCount;
    stats.mFreq = mouseTotal > 0 ? std::round(100.0 * m_middleCount / mouseTotal * 10.0) / 10.0 : 0.0;

    return stats;
}

void KeyCounter::loadData()
{
    QList<DayStats> loaded = m_xlsx->loadRecentDays(1);
    QDate today = QDate::currentDate();

    for (const auto &s : loaded) {
        if (s.date() == today) {
            m_totalKeys = s.keyTotal;
            m_leftCount = s.lCnt;
            m_rightCount = s.rCnt;
            m_middleCount = s.mCnt;

            for (const auto &tk : s.topKeys) {
                int vk = findVkCodeByName(tk.name);
                if (vk > 0)
                    m_keyCounts[vk] = tk.count;
            }
            break;
        }
    }

    refreshData();

    emit keyboardTotalChanged();
    emit mouseLeftChanged();
    emit mouseRightChanged();
    emit mouseMiddleChanged();
    emit mouseTotalChanged();
    emit mouseFreqChanged();
}

void KeyCounter::checkMidnight()
{
    QDate today = QDate::currentDate();
    if (today == m_currentDate)
        return;

    DayStats stats = buildDayStats();
    stats.dateTime.setDate(m_currentDate);
    m_xlsx->saveDay(stats);

    m_keyCounts.clear();
    m_pressedKeys.clear();
    m_leftCount = 0;
    m_rightCount = 0;
    m_middleCount = 0;
    m_totalKeys = 0;

    m_currentDate = today;

    refreshData();

    emit keyboardTotalChanged();
    emit mouseLeftChanged();
    emit mouseRightChanged();
    emit mouseMiddleChanged();
    emit mouseTotalChanged();
    emit elapsedChanged();
    emit mouseFreqChanged();
}

int KeyCounter::findVkCodeByName(const QString &name)
{
    if (name.length() == 1) {
        QChar c = name[0];
        if (c.isLetter())
            return c.toUpper().unicode();
        if (c.isDigit())
            return c.unicode();
    }

    static const QHash<QString, int> reverseNames = {
        {"Space", VK_SPACE},
        {"Enter", VK_RETURN},
        {"Tab", VK_TAB},
        {"Esc", VK_ESCAPE},
        {"Backspace", VK_BACK},
        {"Delete", VK_DELETE},
        {"Insert", VK_INSERT},
        {"Home", VK_HOME},
        {"End", VK_END},
        {"PageUp", VK_PRIOR},
        {"PageDown", VK_NEXT},
        {"\u2190", VK_LEFT},
        {"\u2192", VK_RIGHT},
        {"\u2191", VK_UP},
        {"\u2193", VK_DOWN},
        {"Shift", VK_SHIFT},
        {"LShift", VK_LSHIFT},
        {"RShift", VK_RSHIFT},
        {"Ctrl", VK_CONTROL},
        {"LCtrl", VK_LCONTROL},
        {"RCtrl", VK_RCONTROL},
        {"Alt", VK_MENU},
        {"LAlt", VK_LMENU},
        {"RAlt", VK_RMENU},
        {"CapsLock", VK_CAPITAL},
        {"NumLock", VK_NUMLOCK},
        {"ScrollLock", VK_SCROLL},
        {"LWin", VK_LWIN},
        {"RWin", VK_RWIN},
        {"PrtSc", VK_SNAPSHOT},
        {"Pause", VK_PAUSE},
        {"Num.", VK_DECIMAL},
        {"Num*", VK_MULTIPLY},
        {"Num+", VK_ADD},
        {"Num-", VK_SUBTRACT},
        {"Num/", VK_DIVIDE},
        {"Num,", VK_SEPARATOR},
        {",", VK_OEM_COMMA},
        {".", VK_OEM_PERIOD},
        {"-", VK_OEM_MINUS},
        {"=", VK_OEM_PLUS},
        {";", VK_OEM_1},
        {"/", VK_OEM_2},
        {"`", VK_OEM_3},
        {"[", VK_OEM_4},
        {"\\", VK_OEM_5},
        {"]", VK_OEM_6},
        {"'", VK_OEM_7},
        {"Menu", VK_APPS},
        {"Back", VK_BROWSER_BACK},
        {"Forward", VK_BROWSER_FORWARD},
        {"Refresh", VK_BROWSER_REFRESH},
        {"Search", VK_BROWSER_SEARCH},
        {"HomePg", VK_BROWSER_HOME},
        {"Mute", VK_VOLUME_MUTE},
        {"Vol-", VK_VOLUME_DOWN},
        {"Vol+", VK_VOLUME_UP},
        {"Next", VK_MEDIA_NEXT_TRACK},
        {"Prev", VK_MEDIA_PREV_TRACK},
        {"Stop", VK_MEDIA_STOP},
        {"Play", VK_MEDIA_PLAY_PAUSE},
    };

    auto it = reverseNames.constFind(name);
    if (it != reverseNames.constEnd())
        return it.value();

    if (name.startsWith("Num") && name.length() == 4) {
        int n = name[3].digitValue();
        if (n >= 0 && n <= 9)
            return VK_NUMPAD0 + n;
    }

    if (name.startsWith("F") && name.length() >= 2 && name.length() <= 3) {
        bool ok;
        int n = name.mid(1).toInt(&ok);
        if (ok && n >= 1 && n <= 24)
            return VK_F1 + n - 1;
    }

    if (name.startsWith("0x") && name.length() == 4) {
        bool ok;
        int vk = name.mid(2).toInt(&ok, 16);
        if (ok)
            return vk;
    }

    return 0;
}

#ifdef Q_OS_WIN

LRESULT CALLBACK KeyCounter::keyboardProc(int nCode, WPARAM wParam, LPARAM lParam)
{
    if (nCode >= 0 && s_instance && s_instance->m_recording) {
        KBDLLHOOKSTRUCT *kb = reinterpret_cast<KBDLLHOOKSTRUCT *>(lParam);
        if (wParam == WM_KEYDOWN || wParam == WM_SYSKEYDOWN) {
            s_instance->onKeyDown(static_cast<int>(kb->vkCode));
        } else if (wParam == WM_KEYUP || wParam == WM_SYSKEYUP) {
            s_instance->onKeyUp(static_cast<int>(kb->vkCode));
        }
    }
    return CallNextHookEx(nullptr, nCode, wParam, lParam);
}

LRESULT CALLBACK KeyCounter::mouseProc(int nCode, WPARAM wParam, LPARAM lParam)
{
    Q_UNUSED(lParam)
    if (nCode >= 0 && s_instance && s_instance->m_recording) {
        if (wParam == WM_LBUTTONDOWN) {
            s_instance->onMouseDown(VK_LBUTTON);
        } else if (wParam == WM_RBUTTONDOWN) {
            s_instance->onMouseDown(VK_RBUTTON);
        } else if (wParam == WM_MBUTTONDOWN) {
            s_instance->onMouseDown(VK_MBUTTON);
        }
    }
    return CallNextHookEx(nullptr, nCode, wParam, lParam);
}

#endif

QString KeyCounter::keyName(int vkCode)
{
    if (vkCode >= 'A' && vkCode <= 'Z')
        return QString(QChar(vkCode));

    if (vkCode >= '0' && vkCode <= '9')
        return QString(QChar(vkCode));

    if (vkCode >= VK_NUMPAD0 && vkCode <= VK_NUMPAD9)
        return QString("Num%1").arg(vkCode - VK_NUMPAD0);

    if (vkCode >= VK_F1 && vkCode <= VK_F24)
        return QString("F%1").arg(vkCode - VK_F1 + 1);

    static const QHash<int, QString> names = {
        {VK_SPACE, "Space"},
        {VK_RETURN, "Enter"},
        {VK_TAB, "Tab"},
        {VK_ESCAPE, "Esc"},
        {VK_BACK, "Backspace"},
        {VK_DELETE, "Delete"},
        {VK_INSERT, "Insert"},
        {VK_HOME, "Home"},
        {VK_END, "End"},
        {VK_PRIOR, "PageUp"},
        {VK_NEXT, "PageDown"},
        {VK_LEFT, "\u2190"},
        {VK_RIGHT, "\u2192"},
        {VK_UP, "\u2191"},
        {VK_DOWN, "\u2193"},
        {VK_SHIFT, "Shift"},
        {VK_LSHIFT, "LShift"},
        {VK_RSHIFT, "RShift"},
        {VK_CONTROL, "Ctrl"},
        {VK_LCONTROL, "LCtrl"},
        {VK_RCONTROL, "RCtrl"},
        {VK_MENU, "Alt"},
        {VK_LMENU, "LAlt"},
        {VK_RMENU, "RAlt"},
        {VK_CAPITAL, "CapsLock"},
        {VK_NUMLOCK, "NumLock"},
        {VK_SCROLL, "ScrollLock"},
        {VK_LWIN, "LWin"},
        {VK_RWIN, "RWin"},
        {VK_SNAPSHOT, "PrtSc"},
        {VK_PAUSE, "Pause"},
        {VK_DECIMAL, "Num."},
        {VK_MULTIPLY, "Num*"},
        {VK_ADD, "Num+"},
        {VK_SUBTRACT, "Num-"},
        {VK_DIVIDE, "Num/"},
        {VK_SEPARATOR, "Num,"},
        {VK_OEM_COMMA, ","},
        {VK_OEM_PERIOD, "."},
        {VK_OEM_MINUS, "-"},
        {VK_OEM_PLUS, "="},
        {VK_OEM_1, ";"},
        {VK_OEM_2, "/"},
        {VK_OEM_3, "`"},
        {VK_OEM_4, "["},
        {VK_OEM_5, "\\"},
        {VK_OEM_6, "]"},
        {VK_OEM_7, "'"},
        {VK_OEM_102, "\\"},
        {VK_APPS, "Menu"},
        {VK_BROWSER_BACK, "Back"},
        {VK_BROWSER_FORWARD, "Forward"},
        {VK_BROWSER_REFRESH, "Refresh"},
        {VK_BROWSER_SEARCH, "Search"},
        {VK_BROWSER_HOME, "HomePg"},
        {VK_VOLUME_MUTE, "Mute"},
        {VK_VOLUME_DOWN, "Vol-"},
        {VK_VOLUME_UP, "Vol+"},
        {VK_MEDIA_NEXT_TRACK, "Next"},
        {VK_MEDIA_PREV_TRACK, "Prev"},
        {VK_MEDIA_STOP, "Stop"},
        {VK_MEDIA_PLAY_PAUSE, "Play"},
    };

    auto it = names.constFind(vkCode);
    if (it != names.constEnd())
        return it.value();

    return QString("0x%1").arg(vkCode, 2, 16, QChar('0')).toUpper();
}
