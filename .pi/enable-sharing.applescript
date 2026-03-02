-- AppleScript: 启用 SSH 和屏幕共享
-- 注意：此脚本需要辅助功能权限

tell application "System Settings"
    activate
    delay 2
end tell

tell application "System Events"
    tell process "System Settings"
        -- 等待窗口加载
        delay 2
        
        -- 点击"通用"
        try
            click button "通用" of splitter group 1 of window 1
            delay 1
        end try
        
        -- 点击"共享"
        try
            click button "共享" of splitter group 1 of group 1 of window 1
            delay 2
        end try
        
        -- 尝试启用远程登录
        try
            -- 找到远程登录的开关（通常是第一个）
            click checkbox 1 of group 1 of group 1 of window 1
            delay 1
        end try
    end tell
end tell

-- 打开共享设置面板
open location "x-apple.systempreferences:com.apple.preferences.sharing"
