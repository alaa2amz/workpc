#mk2file.sh
equips_specs="data/equips/*.yaml"
echo \#$equips_specs
equip_tcls=$(echo $equips_specs|sed 's/\.yaml/.tcl/g;s|data/equips/|var/equips/|g')
equip_geos=$(echo $equips_specs|sed 's/\.yaml/.g/g;s|data/equips/|var/equips/|g')
echo "site: $equip_tcls"
echo
for i in $equips_specs
do
	equip_tcl=`echo $i|sed -E 's|.*/(.*).yaml|var/equips/\1.tcl|'`
	echo $equip_tcl: $i
	echo "	echo $i $equip_tcl update"
	echo "	./cas.py pv $i > $equip_tcl"
	echo
done


