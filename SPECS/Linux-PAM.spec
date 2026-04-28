%bcond_with  32bit
%bcond_with  bootstrap
%bcond_without  man

Name:           Linux-PAM
Version:        1.7.2
Release:        1%{?dist}
Summary:        Linux Pluggable Authentication Modules (PAM)
Summary(ru):    Модули аутентификации и управления учетными записями для Linux (PAM)

License:        BSD-3-Clause OR GPL-2.0-or-later
URL:            https://github.com/linux-pam/linux-pam

Source0:        https://github.com/linux-pam/linux-pam/releases/download/v%{version}/%{name}-%{version}.tar.xz
Source1:        pamtmp.conf
Source2:        default-faillock.conf
Source3:        https://src.fedoraproject.org/rpms/pam/raw/rawhide/f/macros.pam
Source11:       other
Source12:       system-account
Source13:       system-auth
Source14:       system-session
Source15:       system-password
Source16:       runuser.pamd
Source17:       runuser-l.pamd

Patch0:         https://raw.githubusercontent.com/vmware/photon/refs/heads/master/SPECS/Linux-PAM/0001-faillock-add-support-to-print-login-failures.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://git.niceos.ru/CORE/specs/src/branch/main/%{name}

%if %{with bootstrap}
BuildRequires:  libselinux-devel
BuildRequires:  gdbm-devel
%endif

Requires:       libselinux
Requires:       gdbm
Requires:       libpwquality%{?_isa}
Requires:       systemd-pam

Provides:       pam%{?_isa}
Provides:       pam

%description
Linux-PAM (Pluggable Authentication Modules) provides a flexible system for
authentication and account management. It allows administrators to configure
how applications authenticate users (for example via passwords, smart cards,
or other mechanisms) without changing the applications themselves.

%description -l ru
Linux-PAM (Pluggable Authentication Modules) — это гибкая система модулей
аутентификации и управления учетными записями. Она позволяет администраторам
настраивать способы аутентификации приложений (например, пароли, смарт-карты
и другие механизмы) без необходимости изменять сами приложения.

%package        devel
Summary:        Development files for Linux-PAM
Summary(ru):    Файлы разработки для Linux-PAM
Requires:       %{name} = %{version}-%{release}
Provides:       pam-devel

%description devel
This subpackage contains the development files for Linux-PAM, including
headers, linker symlinks, pkg-config files, and other resources needed to
build applications and modules that use PAM.

%description -l ru devel
Этот подпакет содержит файлы разработки Linux-PAM: заголовки, ссылки для
линковщика, файлы pkg-config и прочие компоненты, необходимые для сборки
приложений и модулей, использующих PAM.

%if %{with 32bit}
%package_32bit
%endif

%prep
%autosetup -p1

%build
mkdir -pv build64
pushd build64
meson setup .. \
  --prefix=/usr \
  --libdir=/usr/lib \
  --libexecdir=/usr/libexec \
  --bindir=/usr/bin \
  --sbindir=/usr/sbin \
  --includedir=/usr/include \
  --datadir=/usr/share \
  --mandir=/usr/share/man \
  --infodir=/usr/share/info \
  --localedir=/usr/share/locale \
  --sysconfdir=/etc \
  --localstatedir=/var \
  --sharedstatedir=/var/lib \
  --wrap-mode=nodownload \
  --auto-features=auto \
  --buildtype=release \
  -D docdir=/usr/share/doc/Linux-PAM-%{version} && \
ninja
popd

%if %{with 32bit}
%meson32
%endif

%install
pushd build64
DESTDIR=%{buildroot} ninja install
chmod -v 4755 %{buildroot}/usr/sbin/unix_chkpwd
install -v -dm755 %{buildroot}%{_docdir}/%{name}-%{version}
ln -sfv pam_unix.so %{buildroot}%{_libdir}/security/pam_unix_auth.so
ln -sfv pam_unix.so %{buildroot}%{_libdir}/security/pam_unix_acct.so
ln -sfv pam_unix.so %{buildroot}%{_libdir}/security/pam_unix_passwd.so
ln -sfv pam_unix.so %{buildroot}%{_libdir}/security/pam_unix_session.so
install -D -m 0644 %{SOURCE3} %{buildroot}%{_rpmconfigdir}/macros.d/macros.%{name}
popd

%if %{with 32bit}
pushd build32
mkdir -pv %{buildroot}/usr/lib32
DESTDIR=$PWD/DESTDIR ninja install && \
cp -vr DESTDIR/usr/lib32/* %{buildroot}/usr/lib32 && \
rm -rf DESTDIR
popd
%endif

install -v -dm75 %{buildroot}%{_sysconfdir}/pam.d/
install -vm644 %{SOURCE11} %{buildroot}%{_sysconfdir}/pam.d/
install -vm644 %{SOURCE12} %{buildroot}%{_sysconfdir}/pam.d/
install -vm644 %{SOURCE13} %{buildroot}%{_sysconfdir}/pam.d/
install -vm644 %{SOURCE14} %{buildroot}%{_sysconfdir}/pam.d/
install -vm644 %{SOURCE15} %{buildroot}%{_sysconfdir}/pam.d/
install -D -m 0644 %{SOURCE16} %{buildroot}%{_sysconfdir}/pam.d/runuser
install -D -m 0644 %{SOURCE17} %{buildroot}%{_sysconfdir}/pam.d/runuser-l

cp %{SOURCE2} %{buildroot}%{_sysconfdir}/security/faillock.conf

install -d -m 755 %{buildroot}/run/faillock
install -m 0644 -D %{SOURCE1} %{buildroot}/usr/lib/tmpfiles.d/pam.conf

%{_fixperms} %{buildroot}/*

%check
install -v -m755 -d %{_sysconfdir}/pam.d
cat > %{_sysconfdir}/pam.d/other << "EOF"
auth     required       pam_deny.so
account  required       pam_deny.so
password required       pam_deny.so
session  required       pam_deny.so
EOF
%make_build check

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%defattr(-,root,root)
%dir %{_sysconfdir}/security
%config(noreplace) %{_sysconfdir}/security/*.conf
# %attr(755,root,root) %config(noreplace) %{_sysconfdir}/security/namespace.init
# %config(noreplace) %{_sysconfdir}/environment
%config(noreplace) %{_sysconfdir}/pam.d/*
%{_sbindir}/*
%{_libdir}/security/*
%{_libdir}/*.so.*
%{_libdir}/systemd/system/pam_namespace.service
%if %{with man}
%{_mandir}/man5/*
%{_mandir}/man8/*
%endif
%{_libdir}/tmpfiles.d/pam.conf
%dir /run/faillock
%{_datadir}/locale/*/LC_MESSAGES/*
%{_rpmconfigdir}/macros.d/macros.%{name}

%files devel
%defattr(-,root,root)
%{_includedir}/security/*
%{_libdir}/*.so
%if %{with man}
%{_mandir}/man3/*
%endif
%{_docdir}/%{name}-%{version}/*
%{_libdir}/pkgconfig/*.pc

%if %{with 32bit}
%files_32bit
%endif

%changelog
* Tue Apr 28 2026 NiceOS Team <support@niceos.ru> - 1.7.2-1
- EN: - Upgraded to Linux-PAM 1.7.2 with security hardening, stack overflow fixes in pam_access, and enhanced diagnostics in pam_env.
- RU: - Обновлен до Linux-PAM 1.7.2 с усилением безопасности, исправлением переполнения стека в pam_access и улучшенной диагностикой в pam_env.


* Mon Mar 02 2026 NiceOS Team <niceos@ncsgp.ru> - 1.7.0-2
- Fixes
* Tue Jan 07 2025 NiceOS Team <niceos@ncsgp.ru> - 1.7.0-1
- Initial build for NICE OS
  Первая сборка для НАЙС.ОС
