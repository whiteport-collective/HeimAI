param(
  [Parameter(Mandatory)][string]$Path,
  [string]$Item = 'Online only',
  [switch]$List
)
# Finds an entry in a file's or folder's Explorer context menu, submenus included, and invokes it,
# as a right-click would. Used for Google Drive for desktop's Offline access > Online only.
$src = @'
using System;
using System.Runtime.InteropServices;
using System.Text;
using System.Collections.Generic;

public static class ShellMenu {
  [DllImport("shell32.dll", CharSet=CharSet.Unicode)] static extern int SHParseDisplayName(string name, IntPtr bc, out IntPtr pidl, uint sfgaoIn, out uint sfgaoOut);
  [DllImport("shell32.dll")] static extern int SHBindToParent(IntPtr pidl, ref Guid riid, out IntPtr ppv, out IntPtr ppidlLast);
  [DllImport("user32.dll")] static extern IntPtr CreatePopupMenu();
  [DllImport("user32.dll")] static extern bool DestroyMenu(IntPtr h);
  [DllImport("user32.dll")] static extern int GetMenuItemCount(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern bool GetMenuItemInfo(IntPtr h, uint item, bool byPos, ref MENUITEMINFO mii);

  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)]
  struct MENUITEMINFO { public uint cbSize, fMask, fType, fState, wID; public IntPtr hSubMenu, hbmpChecked, hbmpUnchecked, dwItemData; public IntPtr dwTypeData; public uint cch; public IntPtr hbmpItem; }

  [StructLayout(LayoutKind.Sequential)]
  struct CMINVOKECOMMANDINFO { public uint cbSize, fMask; public IntPtr hwnd, lpVerb, lpParameters, lpDirectory; public int nShow; public uint dwHotKey; public IntPtr hIcon; }

  [ComImport, Guid("000214E6-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IShellFolder {
    void ParseDisplayName(); void EnumObjects(); void BindToObject(); void BindToStorage(); void CompareIDs(); void CreateViewObject(); void GetAttributesOf();
    [PreserveSig] int GetUIObjectOf(IntPtr hwnd, uint cidl, [MarshalAs(UnmanagedType.LPArray)] IntPtr[] apidl, ref Guid riid, IntPtr rgf, out IntPtr ppv);
  }
  [ComImport, Guid("000214E4-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IContextMenu {
    [PreserveSig] int QueryContextMenu(IntPtr hmenu, uint index, uint first, uint last, uint flags);
    [PreserveSig] int InvokeCommand(ref CMINVOKECOMMANDINFO ici);
    [PreserveSig] int GetCommandString(UIntPtr id, uint type, IntPtr res, IntPtr name, uint cch);
  }
  [ComImport, Guid("BCFCE0A0-EC17-11D0-8D10-00A0C90F2719"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IContextMenu3 {
    [PreserveSig] int QueryContextMenu(IntPtr hmenu, uint index, uint first, uint last, uint flags);
    [PreserveSig] int InvokeCommand(ref CMINVOKECOMMANDINFO ici);
    [PreserveSig] int GetCommandString(UIntPtr id, uint type, IntPtr res, IntPtr name, uint cch);
    [PreserveSig] int HandleMenuMsg(uint msg, IntPtr w, IntPtr l);
    [PreserveSig] int HandleMenuMsg2(uint msg, IntPtr w, IntPtr l, IntPtr res);
  }

  const uint FIRST = 1;

  static void Walk(IntPtr menu, object cm, string prefix, List<string> lines, string want, ref int found) {
    var cm3 = cm as IContextMenu3;
    int n = GetMenuItemCount(menu);
    for (uint i = 0; i < n; i++) {
      var mii = new MENUITEMINFO(); mii.cbSize = (uint)Marshal.SizeOf(typeof(MENUITEMINFO)); mii.fMask = 0x40 | 0x2 | 0x4 | 0x1; // STRING|ID|SUBMENU
      GetMenuItemInfo(menu, i, true, ref mii);
      string text = "";
      if (mii.cch > 0) {
        mii.cch++; mii.dwTypeData = Marshal.AllocHGlobal((int)mii.cch * 2);
        GetMenuItemInfo(menu, i, true, ref mii);
        text = Marshal.PtrToStringUni(mii.dwTypeData); Marshal.FreeHGlobal(mii.dwTypeData);
      }
      string clean = text.Replace("&", "");
      lines.Add(prefix + clean + (mii.hSubMenu != IntPtr.Zero ? " >" : "") + ((mii.fState & 0x8) != 0 ? " (checked)" : "") + "  [" + mii.wID + "]");
      if (want != null && found < 0 && mii.hSubMenu == IntPtr.Zero && string.Equals(clean, want, StringComparison.OrdinalIgnoreCase)) found = (int)mii.wID;
      if (mii.hSubMenu != IntPtr.Zero) {
        if (cm3 != null) cm3.HandleMenuMsg2(0x0117, mii.hSubMenu, (IntPtr)i, IntPtr.Zero); // WM_INITMENUPOPUP fills lazy submenus
        Walk(mii.hSubMenu, cm, prefix + "  ", lines, want, ref found);
      }
    }
  }

  public static string Run(string path, string want, bool invoke) {
    IntPtr pidl; uint o;
    int hr = SHParseDisplayName(path, IntPtr.Zero, out pidl, 0, out o);
    if (hr != 0) return "cannot parse the path: 0x" + hr.ToString("X");
    Guid iidSF = typeof(IShellFolder).GUID; IntPtr pSF, child;
    hr = SHBindToParent(pidl, ref iidSF, out pSF, out child);
    if (hr != 0) return "cannot bind to the parent: 0x" + hr.ToString("X");
    var sf = (IShellFolder)Marshal.GetObjectForIUnknown(pSF);
    Guid iidCM = typeof(IContextMenu).GUID; IntPtr pCM;
    hr = sf.GetUIObjectOf(IntPtr.Zero, 1, new[] { child }, ref iidCM, IntPtr.Zero, out pCM);
    if (hr != 0) return "no context menu: 0x" + hr.ToString("X");
    var cm = (IContextMenu)Marshal.GetObjectForIUnknown(pCM);
    IntPtr menu = CreatePopupMenu();
    cm.QueryContextMenu(menu, 0, FIRST, 0x7FFF, 0x100); // CMF_EXTENDEDVERBS
    var lines = new List<string>(); int found = -1;
    Walk(menu, cm, "", lines, want, ref found);
    string result;
    if (!invoke) result = string.Join("\n", lines);
    else if (found < 0) result = "not in the menu: " + want + "\n" + string.Join("\n", lines);
    else {
      var ici = new CMINVOKECOMMANDINFO(); ici.cbSize = (uint)Marshal.SizeOf(typeof(CMINVOKECOMMANDINFO));
      ici.lpVerb = (IntPtr)(found - (int)FIRST); ici.nShow = 1;
      hr = cm.InvokeCommand(ref ici);
      result = hr == 0 ? "invoked: " + want : "invoke failed: 0x" + hr.ToString("X");
    }
    DestroyMenu(menu);
    return result;
  }
}
'@
if (-not ('ShellMenu' -as [type])) { Add-Type -TypeDefinition $src }
[ShellMenu]::Run($Path, $Item, -not $List)
# A shell extension may finish its command on this thread's message loop: pump it for a few seconds before exiting.
if (-not $List) {
  Add-Type -AssemblyName System.Windows.Forms
  $until = (Get-Date).AddSeconds(8)
  while ((Get-Date) -lt $until) { [System.Windows.Forms.Application]::DoEvents(); [System.Threading.Thread]::Sleep(50) }
}

